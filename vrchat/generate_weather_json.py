# Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
"""Builds weather.json for E_DX's VRChat weather board.

VRChat worlds can't call weather APIs themselves: Udon can't build URLs at
runtime, and an API key inside a world can be read by anyone. So this script
runs on GitHub Actions, fetches every place in cities.txt and writes one small
JSON file that GitHub Pages serves (github.io is on VRChat's trusted list).

Data comes from Open-Meteo (free, no key). If OPENWEATHERMAP_API_KEY is set,
current conditions come from OpenWeatherMap instead, like weather_checker.py.

Usage: python3 generate_weather_json.py [cities.txt] [output.json]
Only the standard library is used.
"""
import http.client
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

MAX_CITIES = 48     # the first 6 get buttons; all are used for "Near me"
FORECAST_DAYS = 3
KEEP_HOURS = 6       # how long a place keeps its last weather when it can't be fetched
USER_AGENT = "EDX-weather-board/1.0 (+https://github.com/Edx-X11/E_DX-s-weather-script)"

# WMO code -> (description, icon group). Icon groups drive the board's colours.
WMO = {
    0: ("Clear sky", "clear"), 1: ("Mostly clear", "clear"), 2: ("Partly cloudy", "cloud"),
    3: ("Overcast", "cloud"), 45: ("Fog", "fog"), 48: ("Freezing fog", "fog"),
    51: ("Light drizzle", "rain"), 53: ("Drizzle", "rain"), 55: ("Heavy drizzle", "rain"),
    56: ("Freezing drizzle", "rain"), 57: ("Freezing drizzle", "rain"),
    61: ("Light rain", "rain"), 63: ("Rain", "rain"), 65: ("Heavy rain", "rain"),
    66: ("Freezing rain", "rain"), 67: ("Freezing rain", "rain"),
    71: ("Light snow", "snow"), 73: ("Snow", "snow"), 75: ("Heavy snow", "snow"), 77: ("Snow grains", "snow"),
    80: ("Light showers", "rain"), 81: ("Showers", "rain"), 82: ("Violent showers", "rain"),
    85: ("Snow showers", "snow"), 86: ("Heavy snow showers", "snow"),
    95: ("Thunderstorm", "storm"), 96: ("Thunderstorm, hail", "storm"), 97: ("Heavy thunderstorm", "storm"),
    99: ("Thunderstorm, hail", "storm"),
}


def owm_icon(condition_id):
    """OpenWeatherMap condition id -> icon group."""
    if condition_id < 300:
        return "storm"
    if condition_id < 600:
        return "rain"
    if condition_id < 700:
        return "snow"
    if condition_id < 800:
        return "fog"
    return "clear" if condition_id == 800 else "cloud"


def get_json(url, params):
    full = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(full, headers={"User-Agent": USER_AGENT})
    last = None
    for attempt in range(3):          # the APIs occasionally time out; retry a little
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except (OSError, http.client.HTTPException, ValueError) as e:   # OSError covers URLError, timeouts and resets
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"{url}: {last}")


def read_cities(path):
    cities = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                cities.append(line)
    if len(cities) > MAX_CITIES:
        print(f"Note: only the first {MAX_CITIES} places are used")
    return cities[:MAX_CITIES]


def geocode(place):
    name, _, country = place.partition(",")
    params = {"name": name.strip(), "count": 1, "language": "en", "format": "json"}
    if country.strip():
        params["countryCode"] = country.strip().upper()
    data = get_json("https://geocoding-api.open-meteo.com/v1/search", params)
    results = data.get("results") or []
    if not results:
        raise RuntimeError(f"place not found: {place}")
    return results[0]


def open_meteo(lat, lon):
    return get_json("https://api.open-meteo.com/v1/forecast", {
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code,is_day",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "forecast_days": FORECAST_DAYS + 1, "timezone": "auto",
    })


def owm_current(lat, lon, key):
    return get_json("https://api.openweathermap.org/data/2.5/weather",
                    {"lat": lat, "lon": lon, "appid": key, "units": "metric"})


def one_decimal(x):
    return None if x is None else round(float(x), 1)


def build_city(place, owm_key):
    geo = geocode(place)
    lat, lon = geo["latitude"], geo["longitude"]
    om = open_meteo(lat, lon)
    cur, daily = om["current"], om["daily"]

    code = int(cur.get("weather_code", 3))
    desc, icon = WMO.get(code, ("Unknown", "cloud"))
    city = {
        "name": geo.get("name", place.split(",")[0]),
        "country": geo.get("country_code", ""),
        "temp_c": one_decimal(cur.get("temperature_2m")),
        "feels_c": one_decimal(cur.get("apparent_temperature")),
        "humidity": int(round(cur.get("relative_humidity_2m") or 0)),
        "wind_kph": one_decimal(cur.get("wind_speed_10m")),
        "desc": desc,
        "icon": icon,
        "is_day": bool(cur.get("is_day", 1)),
        "local_time": cur.get("time", ""),
        # Current UTC offset (DST included). The board picks the city whose offset
        # is closest to the player's own clock, so no location data is needed.
        "utc_offset_min": int(om.get("utc_offset_seconds", 0)) // 60,
    }

    if owm_key:   # optional: OpenWeatherMap for current conditions, as in weather_checker.py
        try:
            o = owm_current(lat, lon, owm_key)
            city.update({
                "temp_c": one_decimal(o["main"]["temp"]),
                "feels_c": one_decimal(o["main"]["feels_like"]),
                "humidity": int(o["main"]["humidity"]),
                "wind_kph": one_decimal(o["wind"]["speed"] * 3.6),   # m/s -> km/h
                "desc": o["weather"][0]["description"].capitalize(),
                "icon": owm_icon(int(o["weather"][0]["id"])),
            })
        except (KeyError, IndexError, TypeError, RuntimeError) as e:
            print(f"  OpenWeatherMap failed for {place}, using Open-Meteo: {e}")

    # Today's high/low, then the next FORECAST_DAYS days
    times = daily.get("time", [])
    highs, lows, codes = daily.get("temperature_2m_max", []), daily.get("temperature_2m_min", []), daily.get("weather_code", [])
    if highs:
        city["high_c"], city["low_c"] = one_decimal(highs[0]), one_decimal(lows[0])
    forecast = []
    for i in range(1, min(len(times), FORECAST_DAYS + 1)):
        d_desc, d_icon = WMO.get(int(codes[i]), ("Unknown", "cloud"))
        forecast.append({
            "day": datetime.strptime(times[i], "%Y-%m-%d").strftime("%a"),
            "desc": d_desc, "icon": d_icon,
            "high_c": one_decimal(highs[i]), "low_c": one_decimal(lows[i]),
        })
    city["forecast"] = forecast
    return city


def last_published():
    """The weather.json that's online now (PREVIOUS_WEATHER_JSON is its address), or nothing."""
    url = os.environ.get("PREVIOUS_WEATHER_JSON", "").strip()
    if not url:
        return {}
    try:
        data = get_json(url, {"t": int(time.time())})
        return {c["place"]: dict({"fetched_unix": data["updated_unix"]}, **c) for c in data["cities"] if c.get("place")}
    except (RuntimeError, KeyError, TypeError, AttributeError) as e:
        print(f"Note: couldn't read the weather that's online now: {e}")
        return {}


def keep(old, now):
    """A place that couldn't be fetched stays where it was in the list. The boards find places by their position, so
    leaving one out would put every button after it on the wrong place. Old weather is blanked rather than shown."""
    city = dict(old)
    if now - city["fetched_unix"] > KEEP_HOURS * 3600:
        for k in ("temp_c", "feels_c", "humidity", "wind_kph", "high_c", "low_c"):
            city[k] = None
        city.update({"desc": "No weather right now", "icon": "cloud", "forecast": []})
    return city


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    cities_file = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "cities.txt")
    out_file = sys.argv[2] if len(sys.argv) > 2 else "weather.json"
    owm_key = os.environ.get("OPENWEATHERMAP_API_KEY", "").strip()

    cities, failed, got = [], [], 0
    online, started = None, int(time.time())
    for place in read_cities(cities_file):
        print(f"Fetching {place}")
        try:
            cities.append(dict(build_city(place, owm_key), place=place, fetched_unix=started))
            got += 1
        except (RuntimeError, KeyError, ValueError, TypeError) as e:
            failed.append(place)
            if online is None:
                online = last_published()
            if place in online:
                print(f"  keeping the last weather for it: {e}")
                cities.append(keep(online[place], started))
            else:
                print(f"  skipped: {e}")

    if not got:
        sys.exit("No places could be fetched; not writing weather.json (the old one stays online).")

    now = datetime.now(timezone.utc)
    data = {
        "version": 1,
        "updated": now.strftime("%d %b %H:%M UTC"),
        "updated_unix": int(now.timestamp()),
        # Open-Meteo data is CC BY 4.0: this credit is shown next to the data on every board
        "source": "Weather data by OpenWeatherMap & Open-Meteo.com" if owm_key else "Weather data by Open-Meteo.com",
        "cities": cities,
    }
    os.makedirs(os.path.dirname(os.path.abspath(out_file)), exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Wrote {out_file}: {len(cities)} places, {os.path.getsize(out_file)} bytes"
          + (f" (not fetched: {', '.join(failed)})" if failed else ""))


if __name__ == "__main__":
    main()
