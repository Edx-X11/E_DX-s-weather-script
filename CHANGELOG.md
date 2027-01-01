# Changelog

Everything notable in EDX Live Weather (formerly E_DX's Weather Script). Open source under the [GNU GPL v3.0](LICENSE), by EDX_X11.

## Weather Board 1.2.1

Bug fixes:

- **Places stay on their own buttons.** When one place couldn't be fetched it was left out of the list, so every button after it showed the wrong place for half an hour. It now keeps its last weather for up to 6 hours, then shows `--`.
- **Terminal app:** arrow keys and other special keys no longer quit it, a connection that drops halfway or an answer that makes no sense no longer crashes it, and it works in terminals that aren't UTF-8.
- **Browser extension:** picking places quickly can't leave the wrong temperature on the toolbar button, and in New Zealand it shows Auckland like the popup does, not Pago Pago.
- **Website:** a missing temperature shows as `--`, not 0°.
- **Classic Weather Checker:** places in any alphabet can be saved on Windows.

**Unchanged:** the VRChat board, the VCC package, and the Windows and Mac apps.

## Weather Board 1.2.0

- **New: a Mac app.** The same board in its own window on macOS 11 and newer, in one `.dmg` for Apple silicon and Intel. It follows your Mac's light or dark setting and opens links in your own browser. GitHub opens every build on both kinds of Mac and checks that the weather arrives.

**Unchanged:** the VRChat board, the VCC package, the browser extension, and the Windows and Linux apps.

## Weather Board 1.1.2

- **Light mode, Rose Dawn:** the Windows app, the Edge app and the browser extension follow your computer's light or dark setting, with a sun/moon button next to °C to switch. Your choice is remembered; picking the same as your computer goes back to following it. The extension's settings page and the website follow it too.

**Unchanged:** the VRChat board stays dark, and the Linux terminal board uses your terminal's colours.

## Weather Board 1.1.1

- **Firefox extension, signed by Mozilla:** this release includes `edx-live-weather-1.1.1-firefox.xpi`. Open it in Firefox and click **Add**, and it stays installed (no more temporary add-on).
- **Windows app version:** the `.exe`, `.msi` and Windows' installed-apps list now show the release's own version. 1.1.0's Windows files said 1.0.1.

**Unchanged:** the VRChat board, the VCC package, the browser extension's features, and the Windows and Linux apps.

## Weather Board 1.1.0

### Browser extension (Chrome, Edge, Brave, Opera and Firefox)

- **New: EDX Live Weather in your browser's toolbar.** The popup is the same board as every other version, with the same six places, **My location**, **Refresh** and °C/°F.
- **The temperature on the toolbar button.** It shows the place you picked, refreshes every 30 minutes, and its colour follows the weather. You can switch it off in the extension's options.
- **Private by design:**
  - No account, no tracking and no extra permissions: just storage and a 30-minute timer.
  - The extension can only connect to the three weather services the board already uses.
  - In Firefox, **My location** is an optional permission that Firefox asks for the first time you use it. Without it, the extension sends nothing that identifies you.
- **Tested for real:** GitHub builds the extension on every change, loads it into Chromium against the live weather services, and runs Mozilla's add-on checks on the Firefox version.
- **Releases** include the extension for Chrome and for Firefox. With Mozilla API keys in the repository's secrets, a Firefox `.xpi` signed by Mozilla is attached too.

**Unchanged:** the VRChat board, the VCC package, and the Windows and Linux apps.

## Weather Board 1.0.1

### Windows app (.exe and .msi)

- **New: a real installable Windows app,** built with Tauri. It shows the same board as every other version, in a small native window using WebView2 (built into Windows 10 and 11).
- **Three ways to get it:**
  - a setup `.exe` that installs for just you, no admin needed
  - an `.msi` for installing on every account or deploying
  - a portable `.exe` that needs no install
- **Locked down:**
  - The board page keeps its own Content-Security-Policy.
  - The page gets no access to the PC.
  - The window can't be sent to another website.
  - Links open in your normal browser, https only.
- **Build your own:** the full build guide is in `vrchat/windows-app/README.md`. GitHub also builds it on every change.
- **Releases** now include the setup `.exe`, `.msi` and portable `.exe`, with their checksums in `SHA256SUMS`.

**Unchanged:** the VRChat board, the VCC package, the Edge-window app and the Linux terminal app. Their builds are byte-for-byte the same as 1.0.0.

## Weather Board 1.0.0 (VRChat, Windows, Linux): 10 December 2026

The weather script grows from a single Python app into live weather for **VRChat worlds**, the **Windows desktop** and the **Linux terminal**. All three boards share one look (the Blood Moon colours), the same places and the same data.

### VRChat weather board

**On the board:**
- Live weather for a VRChat world: current temperature, feels-like, humidity, wind, today's high and low, and the place's local time.
- A 3-day forecast, with accent colours that follow the weather.
- Buttons for 6 places, plus **My location**, **Refresh** and **°C/°F**.

**My location:**
- **Untrusted URLs on:** players see their own town or region automatically when they join, via a free Cloudflare Worker.
- **Untrusted URLs off:** players get the place whose time zone matches their clock, plus a message saying where to turn the setting on.
- **Coverage:** 48 places cover every time zone in use. The worst gap is 30 minutes.

**How it works:**
- **Not synced:** each player picks their own place, so there's nothing to sync and nothing to break for late joiners. It works in public instances.
- **Ready-made prefab:** `EDX Weather Board.prefab`. Drag it into any scene.
- **Setup tool:** a top-level **EDX Assets** menu (**EDX Assets → Weather Board → Create / Rebuild prefab / Show prefab / Open data page**). It creates the Udon program, builds or updates the prefab, and waits for UdonSharp by itself instead of asking you to retry.
- **Install location:** everything lives in `Assets/EDX Assets/Weather Board/`. Older installs at `Assets/EDX/WeatherBoard` are moved automatically, keeping their file IDs.

**Install options (pick one):**
- **VCC package** `com.edx-x11.weatherboard`: add `https://edx-x11.github.io/E_DX-s-weather-script/vpm.json` to VCC or ALCOM, or use the **Add to VCC** button on the project's GitHub Pages site.
- **`EDX-WeatherBoard.unitypackage`**
- **`EDX-Assets-folder.zip`:** drag the folder into Unity. No package importer involved.

**Requirements:** Unity **2022.3.22f1** (not Unity 6) and VRChat Worlds SDK **3.10.4+**. It was tested in-world with 3.10.6. UdonSharp comes with the SDK. Nothing else is needed: no VRCFury, no TextMeshPro setup.

### Weather data (GitHub Actions and Pages)

- **`vrchat/generate_weather_json.py`:** builds one small `weather.json` for up to 48 places in `vrchat/cities.txt`, with 3-day forecasts and each place's time zone. It uses only Python's standard library.
- **Data sources:** [Open-Meteo](https://open-meteo.com/) (free, no key). OpenWeatherMap is used for current conditions if an `OPENWEATHERMAP_API_KEY` secret is set.
- **Publishing:** the workflow publishes the data to GitHub Pages every 30 minutes, together with the VCC listing. `github.io` is on VRChat's trusted list.
- **Places:** Glasgow is first in `cities.txt`, so it gets the first button.

### "My location" Worker (Cloudflare, free)

- **What it does:** `vrchat/location-worker/worker.js` works out the visitor's approximate area from Cloudflare's IP lookup and returns that area's weather.
- **Privacy:** it stores nothing and never passes the IP on.
- **Load:** answers are cached per ~11 km area, so nearby players share one Open-Meteo call.
- **Requests:** it only accepts GET and HEAD.
- **Setup:** there's a guide that includes Cloudflare sign-up.

### Windows desktop app

- **The board as a desktop app:** it opens in Microsoft Edge's app mode (its own window and icon, no install), with the same layout, colours and data.
- **Shortcuts:** `Create Shortcut.cmd` makes Desktop and Start-menu shortcuts.
- **Signing as EDX_X11:**
  - `Sign App.cmd` creates a code-signing certificate on your PC, with a non-exportable key, and signs the app's script.
  - After that the script runs under **AllSigned**, so if anyone changes it, Windows refuses to run it.
  - The certificate is self-made, so only your PC trusts it.

### Linux terminal app

- **The board in your terminal:** `edx-weather`. It has big-digit temperatures, forecast cards, place buttons and keys (**1-6**, **m**, **r**, **u**, **q**).
- **`edx-weather --once`:** prints the board once, for example under gromfetch in `~/.bashrc`.
- **Requirements:** `python3` only. `install.sh` installs and uninstalls it.

### Security

- **Remote data is checked everywhere:**
  - Text is stripped of control and text-direction characters and length-limited.
  - Numbers must be real and within sane ranges.
  - Weather types come from a fixed list.
- **Unity:** rich-text tags in the data can't restyle the board.
- **Windows:**
  - A Content-Security-Policy allows only the page's own script (pinned by SHA-256) and the 3 weather hosts.
  - Requests have a 15 s timeout and a 256 KB size cap, and redirects aren't followed.
  - The app runs in its own Edge profile with extensions off.
  - The shortcut maker checks `index.html`'s fingerprint, and that Edge is genuinely signed by Microsoft.
- **Linux:** HTTPS only, no redirects. Terminal escape codes are stripped, so a bad reply can't control your terminal.
- **Tested** against deliberately hostile replies on Windows and Linux.

### Building and project

- **`python3 vrchat/build.py all`** builds everything: the Unity package, the VCC package and listing (byte-reproducible), the Windows zip and the Linux tarball, plus `SHA256SUMS`. The **Build weather apps** workflow does the same on every change.
- **Docs and licence:**
  - A full README with setup for every platform, a `CONTRIBUTING.md`, and a GPL-3.0 notice in every source file.
  - The Open-Meteo credit is shown next to the data, as their CC BY 4.0 licence requires.

### Fixes from the first in-world test

- **Temperature:** the big temperature was shrunk by Unity's Best Fit. It now keeps its full size.
- **Background:** the board's background is now solid, so nothing shows through.
- **Status message:** it now says clearly when the weather list isn't published yet.
- **Packaging:** the `.unitypackage` now matches Unity's own layout, and a drag-in folder zip was added because one import silently did nothing.

### Known limits

- **Not tested yet:** the Windows PowerShell scripts (signing, shortcuts), installing through VCC, and Quest/Android.
- **"My location" accuracy:** it's based on the IP address. With a VPN it shows the VPN's location. In VRChat it needs **Allow Untrusted URLs**.
- **Scheduled runs:** GitHub pauses scheduled workflows after 60 days without repo activity.

## Earlier

- **Weather checker fixes and README** (#1): the code was added to the repo, crashes were fixed, the API key moved to `api_key.txt`, and the README was rewritten.
- **Original release:** the PyQt5 and terminal weather checkers using OpenWeatherMap.
