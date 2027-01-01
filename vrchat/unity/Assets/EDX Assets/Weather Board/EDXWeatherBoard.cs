// Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
// E_DX Weather Board: the VRChat "DLC" for E_DX's weather script.
//
// Loads weather.json (built every 30 minutes by GitHub Actions, served by
// GitHub Pages, which VRChat trusts) and shows it on a world-space canvas.
// Build the board with EDX Assets > Weather Board > Create Weather Board.
//
// Everything is local: each player picks their own place, so nothing is synced.
//
// "My location": if Location Url is set (the Cloudflare worker in
// vrchat/location-worker), each player's game asks it for their own area's weather
// when they join. Cloudflare works out the area from the player's IP address; the
// worker stores nothing. That URL isn't on VRChat's trusted list, so it only
// works for players with "Allow Untrusted URLs" on. Everyone else gets the place
// whose time zone matches their clock, plus a prompt explaining how to turn it on.

using System;
using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDK3.Data;
using VRC.SDK3.StringLoading;
using VRC.SDKBase;
using VRC.Udon.Common.Interfaces;

[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class EDXWeatherBoard : UdonSharpBehaviour
{
    [Header("Data")]
    [Tooltip("weather.json on GitHub Pages. github.io is trusted, so players don't need 'Allow Untrusted URLs'.")]
    public VRCUrl weatherUrl = new VRCUrl("https://edx-x11.github.io/E_DX-s-weather-script/weather.json");
    [Tooltip("Minutes between automatic reloads. The file only changes every 30 minutes.")]
    [Range(5f, 120f)] public float refreshMinutes = 15f;
    [Tooltip("E_DX's Cloudflare worker (see vrchat/location-worker). Clear it to use the time-zone match only.")]
    public VRCUrl locationUrl = new VRCUrl("https://edx-weather.m-simpson-unix.workers.dev/");
    [Tooltip("On join, show the place in the player's time zone (worked out on their own computer: nothing is sent anywhere). Their exact area is only looked up when they press My location.")]
    public bool startNearMe = true;
    public bool useFahrenheit = false;

    [Header("Main display")]
    public Text placeText;
    public Text tempText;
    public Text descText;
    public Text detailsText;
    public Text highLowText;
    public Text clockText;
    public Text updatedText;
    public Text statusText;
    public Text unitsButtonText;
    [Tooltip("Small line saying where 'My location' came from.")]
    public Text locationNoteText;
    public Image accentBar;

    [Header("Forecast (3 days)")]
    public Text[] forecastDayTexts;
    public Text[] forecastTempTexts;
    public Text[] forecastDescTexts;
    public Image[] forecastAccents;

    [Header("Place buttons (first 6 places in cities.txt)")]
    public GameObject[] cityButtons;
    public Text[] cityButtonTexts;
    public Image[] cityButtonImages;

    [Header("Colours (Blood Moon)")]
    public Color clearColor = new Color(0.94f, 0.64f, 0.35f);
    public Color nightColor = new Color(0.55f, 0.42f, 0.78f);
    public Color cloudColor = new Color(0.62f, 0.55f, 0.60f);
    public Color rainColor = new Color(0.40f, 0.58f, 0.85f);
    public Color snowColor = new Color(0.88f, 0.90f, 0.96f);
    public Color stormColor = new Color(0.77f, 0.33f, 0.47f);
    public Color fogColor = new Color(0.70f, 0.67f, 0.66f);
    public Color buttonColor = new Color(0.20f, 0.10f, 0.15f);
    public Color buttonSelectedColor = new Color(0.77f, 0.42f, 0.47f);

    private const float ManualRefreshCooldown = 10f;   // VRChat allows one string load per 5 s
    private const float RetryDelay = 60f;

    private const string LocationHelp = "For your exact area, turn on Allow Untrusted URLs (Settings > Comfort & Safety), then press My location.";

    private const int MyLocation = -1;   // _selected value for the player's own area

    private DataList _cities;
    private int _selected;
    private bool _hasData;
    private bool _autoPicked;
    private bool _userPicked;
    private DataDictionary _myCity;
    private bool _hasMyCity;
    private bool _locationPending;
    private bool _locationFailed;
    private float _lastLocationTime = -1000f;
    private bool _retryPending;
    private bool _notPublished;
    private float _lastLoadTime = -1000f;
    private int _selectedOffsetMin;
    private bool _hasOffset;

    private void Start()
    {
        _SetStatus("Loading weather...");
        _UpdateUnitsLabel();
        // No location lookup on join: the worker sees the player's IP address, so it's only asked when they press My location.
        _Load();
        SendCustomEventDelayedSeconds(nameof(_AutoRefresh), Mathf.Max(5f, refreshMinutes) * 60f);
        SendCustomEventDelayedSeconds(nameof(_ClockTick), 30f);
    }

    // ---------------------------------------------------------------- loading

    private void _Load()
    {
        if (weatherUrl == null || string.IsNullOrEmpty(weatherUrl.Get()))
        {
            _SetStatus("No weather URL set on the board.");
            return;
        }
        _lastLoadTime = Time.time;
        VRCStringDownloader.LoadUrl(weatherUrl, this);
    }

    private bool _HasLocationUrl()
    {
        return locationUrl != null && !string.IsNullOrEmpty(locationUrl.Get());
    }

    private void _LoadLocation()
    {
        if (!_HasLocationUrl() || _locationPending) return;
        _locationPending = true;
        _lastLocationTime = Time.time;
        VRCStringDownloader.LoadUrl(locationUrl, this);
    }

    private bool _IsLocationResult(IVRCStringDownload result)
    {
        return _HasLocationUrl() && result.Url != null && result.Url.Get() == locationUrl.Get();
    }

    public void _AutoRefresh()
    {
        _Load();
        if (_hasMyCity) _LoadLocation();
        SendCustomEventDelayedSeconds(nameof(_AutoRefresh), Mathf.Max(5f, refreshMinutes) * 60f);
    }

    public void _RetryLoad()
    {
        _retryPending = false;
        _Load();
    }

    public override void OnStringLoadSuccess(IVRCStringDownload result)
    {
        if (_IsLocationResult(result))
        {
            _OnLocationLoaded(result.Result);
            return;
        }
        DataToken root;
        if (!VRCJson.TryDeserializeFromJson(result.Result, out root) || root.TokenType != TokenType.DataDictionary)
        {
            _OnLoadFailed("the weather file isn't valid JSON");
            return;
        }
        DataToken citiesToken;
        if (!root.DataDictionary.TryGetValue("cities", TokenType.DataList, out citiesToken) || citiesToken.DataList.Count == 0)
        {
            _OnLoadFailed("the weather file has no places in it");
            return;
        }

        _cities = citiesToken.DataList;
        _hasData = true;
        _notPublished = false;

        // Start on the place in the player's time zone (from their clock: no lookup)
        if (startNearMe && !_autoPicked && !_hasMyCity)
        {
            _selected = _NearestIndex();
            _autoPicked = true;
        }
        if (_selected >= _cities.Count) _selected = 0;

        if (updatedText != null)
        {
            DataDictionary d = root.DataDictionary;
            updatedText.text = "Updated " + _Str(d, "updated") + "  ·  " + _Str(d, "source");
        }
        // Clears "Refreshing..." and old errors. Two messages are still true after a refresh, so they stay.
        if (_locationPending && !_hasMyCity) _SetStatus("Finding your location...");
        else if (_locationFailed && !_hasMyCity && !_userPicked) _SetStatus(LocationHelp);
        else _SetStatus("");
        _UpdateCityButtons();
        _ShowSelected();
    }

    public override void OnStringLoadError(IVRCStringDownload result)
    {
        if (_IsLocationResult(result))
        {
            _OnLocationFailed();
            return;
        }
        // 404: weather.json isn't on GitHub Pages yet (or the Weather Url is wrong)
        _notPublished = result.ErrorCode == 404;
        _OnLoadFailed(_notPublished ? "the weather list isn't published yet" : "error " + result.ErrorCode + ": " + result.Error);
    }

    private void _OnLocationLoaded(string text)
    {
        _locationPending = false;
        DataToken root;
        DataToken citiesToken;
        if (!VRCJson.TryDeserializeFromJson(text, out root) || root.TokenType != TokenType.DataDictionary
            || !root.DataDictionary.TryGetValue("cities", TokenType.DataList, out citiesToken)
            || citiesToken.DataList.Count == 0 || citiesToken.DataList[0].TokenType != TokenType.DataDictionary)
        {
            _OnLocationFailed();
            return;
        }
        _myCity = citiesToken.DataList[0].DataDictionary;
        _hasMyCity = true;
        _locationFailed = false;
        // Switch to it unless the player has already picked a place themselves
        if (!_userPicked)
        {
            _selected = MyLocation;
            _autoPicked = true;
        }
        _SetStatus("");
        _UpdateCityButtons();
        _ShowSelected();
    }

    private void _OnLocationFailed()
    {
        _locationPending = false;
        _locationFailed = true;
        if (_hasMyCity) return;   // keep the last good answer quietly
        // Almost always this means "Allow Untrusted URLs" is off for this player
        _SetStatus(LocationHelp);
        if (_selected == MyLocation) _selected = _hasData ? _NearestIndex() : 0;
        if (_hasData) _ShowSelected();
    }

    private void _OnLoadFailed(string reason)
    {
        if (_hasData) _SetStatus("Couldn't refresh (" + reason + "). Showing the last data.");
        else if (_hasMyCity && _notPublished) _SetStatus("Showing your location. The other places appear once the weather list is published.");
        else if (_hasMyCity) _SetStatus("Showing your location. Couldn't load the other places (" + reason + "), retrying in a minute.");
        else _SetStatus("Couldn't load weather (" + reason + "). Retrying in a minute.");
        if (!_retryPending)
        {
            _retryPending = true;
            SendCustomEventDelayedSeconds(nameof(_RetryLoad), RetryDelay);
        }
    }

    // ---------------------------------------------------------------- buttons (wired by the editor tool)

    public void _SelectCity0() { _Select(0); }
    public void _SelectCity1() { _Select(1); }
    public void _SelectCity2() { _Select(2); }
    public void _SelectCity3() { _Select(3); }
    public void _SelectCity4() { _Select(4); }
    public void _SelectCity5() { _Select(5); }

    public void _NearMe()
    {
        if (_hasMyCity)
        {
            _userPicked = false;
            _selected = MyLocation;
            _SetStatus("");
            _UpdateCityButtons();
            _ShowSelected();
            if (Time.time - _lastLocationTime > refreshMinutes * 60f) _LoadLocation();
            return;
        }
        if (_HasLocationUrl())
        {
            // Try again: the player may have just turned on Allow Untrusted URLs
            if (_locationPending)
            {
                _SetStatus("Still finding your location, give it a few seconds.");
                return;
            }
            _userPicked = false;
            _SetStatus("Finding your location...");
            _LoadLocation();
        }
        if (_hasData)
        {
            _selected = _NearestIndex();
            _UpdateCityButtons();
            _ShowSelected();
            if (!_HasLocationUrl()) _SetStatus("Showing the nearest place to your time zone.");
        }
    }

    public void _ToggleUnits()
    {
        useFahrenheit = !useFahrenheit;
        _UpdateUnitsLabel();
        if (_hasData || _hasMyCity) _ShowSelected();
    }

    public void _RefreshButton()
    {
        if (Time.time - _lastLoadTime < ManualRefreshCooldown)
        {
            _SetStatus("Just refreshed, try again in a few seconds.");
            return;
        }
        _SetStatus("Refreshing...");
        _Load();
        if (_hasMyCity) _LoadLocation();
    }

    public void _ClockTick()
    {
        _UpdateClock();
        SendCustomEventDelayedSeconds(nameof(_ClockTick), 30f);
    }

    private void _Select(int index)
    {
        if (!_hasData || index < 0 || index >= _cities.Count) return;
        _selected = index;
        _userPicked = true;
        _SetStatus("");
        _UpdateCityButtons();
        _ShowSelected();
    }

    // ---------------------------------------------------------------- "Near me"

    /// Index of the place whose UTC offset is closest to the player's clock.
    private int _NearestIndex()
    {
        int playerOffset = Mathf.RoundToInt((float)DateTime.Now.Subtract(DateTime.UtcNow).TotalMinutes / 15f) * 15;
        int best = 0;
        int bestDiff = int.MaxValue;
        int bestRaw = int.MaxValue;
        for (int i = 0; i < _cities.Count; i++)
        {
            if (_cities[i].TokenType != TokenType.DataDictionary) continue;
            double off = _Num(_cities[i].DataDictionary, "utc_offset_min");
            if (off != off) continue;   // NaN: no offset in the file
            int raw = Mathf.Abs((int)off - playerOffset);
            int diff = raw % 1440;
            if (diff > 720) diff = 1440 - diff;   // +12h and -11h are 1 hour apart on the clock
            // Closest clock time wins. On a tie, prefer the same real offset over one a day
            // away (New Zealand at +13 should get Auckland, not Pago Pago at -11).
            // A remaining tie keeps the place listed first in cities.txt.
            if (diff < bestDiff || (diff == bestDiff && raw < bestRaw))
            {
                bestDiff = diff;
                bestRaw = raw;
                best = i;
            }
        }
        return best;
    }

    // ---------------------------------------------------------------- display

    private void _ShowSelected()
    {
        DataDictionary c;
        if (_selected == MyLocation)
        {
            if (!_hasMyCity) return;
            c = _myCity;
        }
        else
        {
            if (!_hasData || _selected >= _cities.Count || _cities[_selected].TokenType != TokenType.DataDictionary) return;
            c = _cities[_selected].DataDictionary;
        }
        _SetText(locationNoteText, _selected == MyLocation
            ? "My location: your area, worked out from your IP address by this world's weather server. Nothing is stored."
            : "");

        string country = _Str(c, "country");
        _SetText(placeText, _Str(c, "name") + (country.Length > 0 ? ", " + country : ""));
        _SetText(tempText, _Temp(_Num(c, "temp_c")));
        _SetText(descText, _Str(c, "desc"));

        double wind = _Num(c, "wind_kph");
        string windText = wind != wind ? "--"
            : useFahrenheit ? Mathf.RoundToInt((float)(wind * 0.621371)) + " mph"
            : Mathf.RoundToInt((float)wind) + " km/h";
        double humidity = _Num(c, "humidity");
        _SetText(detailsText, "Feels " + _Temp(_Num(c, "feels_c"))
            + "   Humidity " + (humidity != humidity ? "--" : Mathf.RoundToInt((float)humidity) + "%")
            + "   Wind " + windText);
        _SetText(highLowText, "H " + _Temp(_Num(c, "high_c")) + "   L " + _Temp(_Num(c, "low_c")));

        bool isDay = true;
        DataToken dayToken;
        if (c.TryGetValue("is_day", TokenType.Boolean, out dayToken)) isDay = dayToken.Boolean;
        if (accentBar != null) accentBar.color = _IconColor(_Str(c, "icon"), isDay);

        double off = _Num(c, "utc_offset_min");
        _hasOffset = off == off;   // NaN: no offset in the file
        _selectedOffsetMin = _hasOffset ? (int)off : 0;
        _UpdateClock();

        DataToken forecastToken;
        DataList forecast = null;
        if (c.TryGetValue("forecast", TokenType.DataList, out forecastToken)) forecast = forecastToken.DataList;
        int slots = forecastDayTexts == null ? 0 : forecastDayTexts.Length;
        for (int i = 0; i < slots; i++)
        {
            bool has = forecast != null && i < forecast.Count && forecast[i].TokenType == TokenType.DataDictionary;
            if (!has)
            {
                _SetText(forecastDayTexts[i], "");
                _SetArrayText(forecastTempTexts, i, "");
                _SetArrayText(forecastDescTexts, i, "");
                continue;
            }
            DataDictionary f = forecast[i].DataDictionary;
            _SetText(forecastDayTexts[i], _Str(f, "day"));
            _SetArrayText(forecastTempTexts, i, _Temp(_Num(f, "high_c")) + " / " + _Temp(_Num(f, "low_c")));
            _SetArrayText(forecastDescTexts, i, _Str(f, "desc"));
            if (forecastAccents != null && i < forecastAccents.Length && forecastAccents[i] != null)
                forecastAccents[i].color = _IconColor(_Str(f, "icon"), true);
        }
    }

    private void _UpdateCityButtons()
    {
        if (cityButtons == null) return;
        for (int i = 0; i < cityButtons.Length; i++)
        {
            bool exists = _hasData && i < _cities.Count && _cities[i].TokenType == TokenType.DataDictionary;
            if (cityButtons[i] != null) cityButtons[i].SetActive(exists);
            if (!exists) continue;
            _SetArrayText(cityButtonTexts, i, _Str(_cities[i].DataDictionary, "name"));
            if (cityButtonImages != null && i < cityButtonImages.Length && cityButtonImages[i] != null)
                cityButtonImages[i].color = i == _selected ? buttonSelectedColor : buttonColor;
        }
    }

    private void _UpdateClock()
    {
        if (clockText == null || !(_hasData || _hasMyCity)) return;
        clockText.text = !_hasOffset ? "" : "Local time " + DateTime.UtcNow.AddMinutes(_selectedOffsetMin).ToString("HH:mm");
    }

    private void _UpdateUnitsLabel()
    {
        _SetText(unitsButtonText, useFahrenheit ? "°F" : "°C");
    }

    private void _SetStatus(string message)
    {
        _SetText(statusText, message);
    }

    // ---------------------------------------------------------------- helpers

    private string _Temp(double celsius)
    {
        if (celsius != celsius) return "--";   // NaN: missing value
        double v = useFahrenheit ? celsius * 9.0 / 5.0 + 32.0 : celsius;
        return Mathf.RoundToInt((float)v) + "°";
    }

    private Color _IconColor(string icon, bool isDay)
    {
        if (icon == "clear") return isDay ? clearColor : nightColor;
        if (icon == "rain") return rainColor;
        if (icon == "snow") return snowColor;
        if (icon == "storm") return stormColor;
        if (icon == "fog") return fogColor;
        return cloudColor;
    }

    private double _Num(DataDictionary d, string key)
    {
        DataToken t;
        if (d.TryGetValue(key, TokenType.Double, out t)) return t.Double;
        return double.NaN;
    }

    private string _Str(DataDictionary d, string key)
    {
        DataToken t;
        if (d.TryGetValue(key, TokenType.String, out t)) return t.String;
        return "";
    }

    private void _SetText(Text target, string value)
    {
        if (target != null) target.text = value;
    }

    private void _SetArrayText(Text[] targets, int index, string value)
    {
        if (targets != null && index < targets.Length && targets[index] != null) targets[index].text = value;
    }
}
