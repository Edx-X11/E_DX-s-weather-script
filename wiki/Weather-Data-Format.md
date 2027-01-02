# Weather Data Format

Every field in **`weather.json`**, the file all the boards read. It's public, so you can use it in your own projects too, as long as you credit Open-Meteo.

**Live file:** <https://edx-x11.github.io/E_DX-s-weather-script/weather.json>

**Updated:** every 30 minutes, at :07 and :37.

---

## Example (one place, made-up values)

```json
{
  "version": 1,
  "updated": "10 Dec 10:09 UTC",
  "updated_unix": 1796897340,
  "source": "Weather data by Open-Meteo.com",
  "cities": [
    {
      "name": "Glasgow",
      "country": "GB",
      "temp_c": 9.9,
      "feels_c": 6.8,
      "humidity": 87,
      "wind_kph": 21.6,
      "desc": "Light rain",
      "icon": "rain",
      "is_day": true,
      "local_time": "2026-12-10T10:00",
      "utc_offset_min": 0,
      "high_c": 10.8,
      "low_c": 6.1,
      "forecast": [
        { "day": "Fri", "desc": "Overcast", "icon": "cloud", "high_c": 9.4, "low_c": 4.2 },
        { "day": "Sat", "desc": "Rain",     "icon": "rain",  "high_c": 8.1, "low_c": 3.9 },
        { "day": "Sun", "desc": "Mostly clear", "icon": "clear", "high_c": 6.0, "low_c": 0.7 }
      ],
      "place": "Glasgow,GB",
      "fetched_unix": 1796897340
    }
  ]
}
```

---

## Top level

| Field | Type | Meaning |
|---|---|---|
| `version` | number | The format version (currently `1`). It changes only if fields are removed or change meaning. |
| `updated` | string | When the file was made, ready to show, like `"10 Dec 10:09 UTC"` |
| `updated_unix` | number | The same time, in seconds since 1970 (UTC) |
| `source` | string | **The data credit, which must be shown with the data:** `"Weather data by Open-Meteo.com"`, or `"Weather data by OpenWeatherMap & Open-Meteo.com"` when OpenWeatherMap supplied the current conditions |
| `cities` | array | Up to 48 places, in the same order as `cities.txt`. The first 6 are the buttons. |

## Each place

| Field | Type | Meaning |
|---|---|---|
| `name` | string | Place name, from Open-Meteo's geocoder (`"New York"`) |
| `country` | string | Two-letter country code (`"US"`) |
| `temp_c` | number | Temperature now, °C, one decimal |
| `feels_c` | number | Feels-like temperature, °C |
| `humidity` | number | Relative humidity, % (whole number) |
| `wind_kph` | number | Wind speed at 10 m, km/h |
| `desc` | string | Weather description ([list](#descriptions)) |
| `icon` | string | Weather type ([list](#weather-types-icon)): picks the board colour |
| `is_day` | bool | `false` at night. A clear sky at night uses the night colour. |
| `local_time` | string | The time of the reading, in the place's local time (ISO, no seconds) |
| `utc_offset_min` | number | The place's offset from UTC right now, **in minutes**, daylight saving included (`-300` for New York in winter). Used for the clock and the [time-zone fallback](Places-and-Time-Zones#the-time-zone-fallback). |
| `high_c` / `low_c` | number | Today's high and low, °C |
| `forecast` | array | The next **3** days |
| `place` | string | The line in `cities.txt` this place comes from (`"Glasgow,GB"`) |
| `fetched_unix` | number | When this place's weather was fetched. Older than the file if it couldn't be fetched this time: a place keeps its last weather for up to 6 hours, then its numbers are `null`. Show `null` as `--`. |

## Each forecast day

| Field | Type | Meaning |
|---|---|---|
| `day` | string | Short day name: `Mon` … `Sun` |
| `desc` | string | Description for the day |
| `icon` | string | Weather type for the day |
| `high_c` / `low_c` | number | The day's high and low, °C |

---

## Weather types (`icon`)

| `icon` | Board colour | Includes |
|---|---|---|
| `clear` | orange (day) / purple (night) | Clear sky, Mostly clear |
| `cloud` | dusty mauve | Partly cloudy, Overcast, and anything unknown |
| `fog` | grey | Fog, Freezing fog |
| `rain` | blue | all drizzle, rain and showers, including freezing |
| `snow` | icy white | Light snow, Snow, Heavy snow, Snow grains, Snow showers |
| `storm` | blood red | Thunderstorm, Thunderstorm with hail, Heavy thunderstorm |

## Descriptions

These come from Open-Meteo's WMO weather codes:

| WMO code | `desc` | `icon` |
|---|---|---|
| 0 | Clear sky | clear |
| 1 | Mostly clear | clear |
| 2 | Partly cloudy | cloud |
| 3 | Overcast | cloud |
| 45 / 48 | Fog / Freezing fog | fog |
| 51 / 53 / 55 | Light drizzle / Drizzle / Heavy drizzle | rain |
| 56 / 57 | Freezing drizzle | rain |
| 61 / 63 / 65 | Light rain / Rain / Heavy rain | rain |
| 66 / 67 | Freezing rain | rain |
| 71 / 73 / 75 | Light snow / Snow / Heavy snow | snow |
| 77 | Snow grains | snow |
| 80 / 81 / 82 | Light showers / Showers / Violent showers | rain |
| 85 / 86 | Snow showers / Heavy snow showers | snow |
| 95 | Thunderstorm | storm |
| 96 / 99 | Thunderstorm, hail | storm |
| 97 | Heavy thunderstorm | storm |

When OpenWeatherMap supplies the current conditions, `desc` is OpenWeatherMap's own wording (such as "Broken clouds"). It's mapped to the same six types.

---

## The "My location" reply

The [Worker](My-Location-Worker) replies in **the same format**, with:
- exactly one place in `cities`
- `"precise": true` at the top level
- the place name from Cloudflare (town, region or country; `"Your area"` if unknown)

| HTTP status | Meaning |
|---|---|
| `200` | the weather for the visitor's area |
| `405` | not a GET or HEAD request |
| `502` | Open-Meteo didn't answer |
| `503` | Cloudflare couldn't tell where the visitor is |

---

## How the boards treat the data

**Never trusted blindly.**
- **Every board** checks that each value is the right type, and treats an unknown `icon` as `cloud`.
- **The Windows and Linux apps also:**
  - remove control and text-direction characters
  - cap text length
  - reject numbers that aren't finite, or that are absurdly large
  - reject UTC offsets beyond ±15 h
- **The VRChat board** has Unity rich text off, so a name like `<color=red>` shows as plain text. Its text boxes are a fixed size.

## Using it in your own project

You may, with credit. The data is **CC BY 4.0** from Open-Meteo:
- show the `source` text next to the data
- link to Open-Meteo.com if you can

Open-Meteo's **free** service is for **non-commercial** use, and that covers this file too. Please don't hammer it either: it only changes every 30 minutes.
