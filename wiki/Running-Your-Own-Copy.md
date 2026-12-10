# Running Your Own Copy

Fork the project and run everything yourself: your own weather data, your own places, your own "My location" Worker. It's all free.

**Why bother?**
- **Different places:** choose your own buttons and city list.
- **No reliance on E_DX:** your boards keep working whatever happens to E_DX's copy.
- **OpenWeatherMap:** use it for current conditions.
- **Changes:** change the board itself and share your version.

---

## 1. Fork

On [the repo](https://github.com/Edx-X11/E_DX-s-weather-script), click **Fork**. You get your own copy at `github.com/<you>/E_DX-s-weather-script`. You can rename it; the steps below call it `<repo>`.

## 2. Publish your weather data

1. In your fork: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
   - **Don't** click either "Configure" suggestion; the repo already has its workflow.
2. **Actions** → enable workflows if asked → **VRChat weather board data → Run workflow**.
3. When it's green, your files are live:

| File | Address |
|---|---|
| Weather data | `https://<you>.github.io/<repo>/weather.json` |
| VCC listing | `https://<you>.github.io/<repo>/vpm.json` |
| Status page | `https://<you>.github.io/<repo>/` |

From now on it updates every 30 minutes by itself.

**Optional, OpenWeatherMap for current conditions:**
1. Go to **Settings → Secrets and variables → Actions → New repository secret**.
2. Name it **`OPENWEATHERMAP_API_KEY`** and paste your key as the value.
3. The forecast still comes from Open-Meteo, and the credit changes to "OpenWeatherMap & Open-Meteo.com".

**Keep it alive:** GitHub pauses scheduled workflows after **60 days** with no activity in a repo. If the "Updated" time stops moving, push any change or run the workflow by hand.

## 3. Choose your places

Edit **`vrchat/cities.txt`**. The first 6 lines become the buttons, and there are up to 48 lines in total. Rules and tips: [Places and Time Zones](Places-and-Time-Zones#changing-the-places).

## 4. Set up your own "My location"

Follow [My Location Worker → Run your own](My-Location-Worker#run-your-own-about-10-minutes-free-no-coding). It takes about 10 minutes on Cloudflare's free plan. Remember to turn logs off.

## 5. Point everything at your copies

| App | What to change |
|---|---|
| **VRChat board** | Select the board → **Weather Url** = your `weather.json`, **Location Url** = your Worker. Then re-upload the world. VRChat only accepts URLs set before upload. |
| **Windows apps** | In `vrchat/desktop-app/index.html`: the `PAGES` and `WORKER` constants **and** the matching hosts in the `Content-Security-Policy` `connect-src` line. Then run `python3 vrchat/build.py windows` to refresh the security fingerprints. Rebuild the [Windows app](Building-the-Windows-App) too, which uses the same page. |
| **Linux terminal** | The `PAGES` and `WORKER` lines near the top of `vrchat/terminal/edx-weather` |
| **Unity board defaults** (for everyone using your package) | The `weatherUrl` / `locationUrl` defaults in `EDXWeatherBoard.cs` |

## 6. Your own VCC listing (optional)

To share your changed board as a VCC package:
1. In `vrchat/vpm/com.edx-x11.weatherboard/package.json`, change:
   - **`name`** to your own ID (for example `com.yourname.weatherboard`), and rename the folder to match
   - **`displayName`** and **`author`**
   - **`url`** to your Pages address
2. In `vrchat/build.py`, set **`PAGES_BASE`** to your Pages address, and give the listing its own `id`.
3. Update the "Add to VCC" link in `vrchat/pages/index.html`.
4. Push. Your listing appears at `https://<you>.github.io/<repo>/vpm.json`.

**Use your own package name.** Reusing `com.edx-x11.weatherboard` would clash with E_DX's package in people's VCC.

## The licence, briefly

GPL-3.0 means you can change and share your copy freely, but:
- **Source:** if you distribute it, share your source under the same licence.
- **Notices:** keep the copyright and licence notices.
- **The data credit:** keep "Weather data by Open-Meteo.com" next to the data. That's CC BY 4.0, Open-Meteo's requirement.
- **Commercial use:** Open-Meteo's free service is **non-commercial**. If your copy makes money, you need their paid plan.

More in [Credits and Licence](Credits-and-Licence).
