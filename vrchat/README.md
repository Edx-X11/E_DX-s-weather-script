# VRChat Weather Board (DLC)

A live weather board for VRChat worlds, built on E_DX's weather script.

![Weather board](docs/weather-board-mockup.png)
*artistic mockup*

```
cities.txt  ──►  GitHub Actions (every 30 min)  ──►  GitHub Pages: weather.json  ──►  VRChat world board
              generate_weather_json.py            edx-x11.github.io/...             EDXWeatherBoard (Udon)
```

## Why it works this way

- **Udon can't build web addresses while the world runs**, so a world can't ask a weather API for "London" directly.
- **An API key in a world isn't secret.** Anyone can pull it out of the world files.
- **VRChat only loads text from trusted sites** unless each player turns on "Allow Untrusted URLs". GitHub Pages (`*.github.io`) is trusted.

So GitHub fetches the weather on a schedule and publishes one small file. The world only ever reads that file.

## One-time setup (repo owner)

1. **Settings → Pages → Build and deployment → Source: GitHub Actions**.
2. **Actions → VRChat weather board data → Run workflow**.
3. Open https://edx-x11.github.io/E_DX-s-weather-script/ to check it worked. You should see a card for each place.
4. *(Optional)* To use OpenWeatherMap for current conditions, add a repository secret called `OPENWEATHERMAP_API_KEY`. Without it, everything comes from [Open-Meteo](https://open-meteo.com/), which is free and needs no key.

> GitHub pauses scheduled workflows after 60 days with no repo activity. If the board's "Updated" time stops moving, run the workflow by hand, or push any commit.

## Add the board to a world

1. Download `EDX-WeatherBoard.unitypackage` from this folder and double-click it with your world project open in Unity.
2. Choose **Tools → E_DX → Weather Board → Create Weather Board**. The board appears in front of the Scene view camera, 1.8 m × 1.2 m.
3. Move or rotate it where you like. Its back (+Z) should face away from players.
4. Press Play (ClientSim) or use Build & Test.

What the board shows:
- Current temperature, feels-like, humidity, wind, today's high and low, and the place's local time
- A 3-day forecast
- Buttons for the first 6 places, plus **My location**, **Refresh** and **°C/°F**

The accent colours follow the weather and match the Blood Moon rice.

On the board's Inspector you can set:
- the data URL
- how often it reloads
- the **Location Url** for "My location", and whether it opens on load
- the default unit
- every colour

## My location

Players see their **own area's** weather automatically when they join. This needs one extra piece: a free Cloudflare Worker, set up with the steps in [`location-worker/`](location-worker/README.md). The board already points at E_DX's Worker (`https://edx-weather.m-simpson-unix.workers.dev/`). If you run your own, paste its URL into **Location Url** on the board.

| Player | What they see |
|---|---|
| Has **Allow Untrusted URLs** on | Their own town or region, worked out from their IP address. The board says so in a small line at the bottom. |
| Has it off | The place in their time zone (see below), plus a message telling them where the setting is. After turning it on, they press **My location**. |
| Board has no Location Url set | The place in their time zone. |

## Choosing places

Edit `cities.txt`: one place per line, up to 48, written as `City` or `City,CountryCode`.
- The first 6 get buttons.
- All of them are used as the fallback for **My location**, which picks the place whose UTC offset is closest to the player's clock. When two places share a time zone, the one higher in the list wins.
- Pushing a change to `cities.txt` republishes the data straight away.

## Rebuild the package

```bash
python3 vrchat/build_unitypackage.py
```

## Builds: Unity, Windows, Linux

| Build | What you get | Folder |
|---|---|---|
| **Unity** | `EDX-WeatherBoard.unitypackage`: the board for VRChat worlds | `unity/` |
| **Windows** | `EDX-Weather-Windows.zip`: the desktop app, signable as EDX_X11 | [`desktop-app/`](desktop-app/README.md) |
| **Linux** | `edx-weather-linux.tar.gz`: the terminal app | [`terminal/`](terminal/README.md) |

```bash
python3 vrchat/build.py all        # or: unity | windows | linux
```

The files go to `dist/` with a `SHA256SUMS` list.

Every push to `vrchat/` also builds all three on GitHub. Download them from **Actions → Build weather apps → the latest run → Artifacts**.

All three share the same safety rules:
- **Hosts:** only the three weather hosts are contacted.
- **Text:** text from the network is cleaned before it's shown. On Unity, rich-text tags are turned off; in the terminal, escape codes are stripped.
- **Numbers:** they must be real and within sane ranges.
