# How It Works

The big picture: where the weather comes from, how it reaches each board, and why it's built this way.

```
                         every 30 minutes
 vrchat/cities.txt ──► GitHub Actions ──────────► GitHub Pages
  (48 places)          generate_weather_json.py    weather.json  ─────┐
                       asks Open-Meteo             vpm.json (VCC)     │
                       (or OpenWeatherMap)         status page        │
                                                                      ▼
                                                   ┌──► VRChat board (Udon)
 you / a player ──► Cloudflare Worker ──► Open-Meteo├──► Windows app / Edge-window app
                    "My location":                  └──► Linux terminal app
                    area from your IP
```

---

## Part 1: the place list, on a schedule

1. **[`vrchat/cities.txt`](Places-and-Time-Zones)** lists 48 places. The first 6 become the buttons.
2. **Every 30 minutes,** at 7 and 37 past the hour, the **VRChat weather board data** GitHub Action runs `vrchat/generate_weather_json.py`. For each place it:
   - looks up the place's coordinates with Open-Meteo's geocoder
   - gets the current weather, today's high and low, and a 3-day forecast
   - turns Open-Meteo's weather codes into a description and a weather type, which picks the board colour
   - records the place's current UTC offset, daylight saving included
   - optionally takes the current conditions from **OpenWeatherMap** instead, if the repo has an `OPENWEATHERMAP_API_KEY` secret
3. **It writes one file, `weather.json`** ([format](Weather-Data-Format)), about 20 KB.
4. **The same workflow publishes to GitHub Pages:**
   - `weather.json`
   - the **VCC listing** `vpm.json` and the package zip
   - a small status page
5. **It's resilient:** each request is retried, a place that fails is skipped, and if *every* place fails nothing is published, so the last good file stays online.

**Why GitHub, and not the board asking a weather API directly?** VRChat worlds have three hard limits:
- **Fixed addresses.** Udon can't build a web address while the world runs; every URL must be set before upload. So it can't ask "weather for lat X, lon Y".
- **No secrets.** Anyone can read a world's files, so an API key inside a world isn't secret.
- **Trusted sites only.** VRChat only loads text from trusted sites unless a player turns on *Allow Untrusted URLs*. **`*.github.io` is trusted**, so every player can load `weather.json` with default settings.

So GitHub does the fetching, and the world just reads one file. The other apps use the same file, so every board shows the same data.

---

## Part 2: "My location", on request

Each player's own area can't be in a fixed list, so a tiny **[Cloudflare Worker](My-Location-Worker)** answers it:

1. The board (or app) loads the Worker's address.
2. **Cloudflare works out the visitor's rough area** (city, latitude and longitude) from their IP address, for every request it handles.
3. **The Worker asks Open-Meteo for that spot's weather.** It sends the coordinates rounded to about 11 km, never the IP address.
4. **It replies in the same format** as `weather.json`, with one place in it.
5. **Answers are cached for 15 minutes** per ~11 km square, so neighbours share one Open-Meteo request.

**In VRChat, `workers.dev` isn't trusted,** so this only works for players with **Allow Untrusted URLs** on. Everyone else gets the [time-zone fallback](Places-and-Time-Zones#the-time-zone-fallback): the board picks the place whose UTC offset is closest to the player's own clock. It never needs the player's location for that.

---

## Part 3: the boards

| Board | Loads data with | Remembers your choice in |
|---|---|---|
| VRChat (UdonSharp) | `VRCStringDownloader`, parsed with `VRCJson` | nothing: resets each visit |
| Windows app | `fetch` inside WebView2 | WebView2 local storage |
| Edge-window app | `fetch` inside Edge app mode | Edge profile local storage |
| Linux terminal | Python `urllib` | `~/.config/edx-weather/settings.json` |

**What every board does:**
- loads `weather.json`
- starts on **My location**, or the time-zone match while that loads or if it fails
- **refreshes every 15 minutes**
- checks every value before showing it

They all share the same 1200 × 840 layout and Blood Moon colours. The Windows and terminal apps scale it to fit their window.

**The board's clock** comes from your device's UTC time plus the place's offset, so it ticks every minute without new data.

---

## Part 4: packaging and releases

| Workflow | Runs | Does |
|---|---|---|
| **VRChat weather board data** (`vrchat-weather.yml`) | every 30 min, on pushes to `vrchat/`, by hand | weather data + VCC listing → GitHub Pages |
| **Build weather apps** (`build-apps.yml`) | on every change to `vrchat/` | builds everything; builds and **tests** the Windows app on a real Windows machine |
| **Release weather apps** (`release.yml`) | by hand, with a version | builds, tests, and publishes a GitHub release with every download |

See [Building From Source](Building-From-Source) and [Releases and Versions](Releases-and-Versions).

---

## Costs and limits

| Service | Plan | Limit | Used |
|---|---|---|---|
| GitHub Actions | free (public repo) | unlimited minutes for public repos | ~1 min every 30 min |
| GitHub Pages | free | 100 GB/month bandwidth | ~20 KB per board load |
| Cloudflare Workers | free | 100,000 requests/day | one per player join, when untrusted URLs are on |
| Open-Meteo | free, non-commercial | 10,000 calls/day | ~100 calls per data run (48 places × geocode + forecast), plus Worker cache misses |

All free, as long as the project stays non-commercial. Open-Meteo's free tier requires that. See [FAQ](FAQ#can-i-sell-it-or-use-it-commercially).

**GitHub pauses scheduled workflows** in repos with no activity for 60 days. If the "Updated" time stops moving, run the workflow by hand or push any change.
