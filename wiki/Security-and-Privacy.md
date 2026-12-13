# Security and Privacy

> ## 💗 PEACE OF MIND FOR YOU, THE USER <3
> **The short version:**
> - **No accounts.**
> - **No tracking, no analytics, no cookies.**
> - **Nothing about you is stored anywhere.**
> - **E_DX, the developer, can't see your IP address or where you are.**
>
> Everything below explains exactly how, so you don't have to take it on trust.

What leaves your device, who can see what, and how each app protects itself from bad data.

---

## In one paragraph

EDX Live Weather has no accounts, no tracking, no analytics and no cookies. The weather list comes from a public file on GitHub Pages. "My location" goes through a small Cloudflare Worker that **stores nothing and keeps no logs**. **E_DX, the developer, can't see your IP address or location.** Every app treats the data it receives as untrusted and checks it before showing it.

---

## What leaves your device

| Request | Goes to | Who sees your IP | Contains |
|---|---|---|---|
| The weather list | GitHub Pages (`edx-x11.github.io`) | GitHub, as for any website | nothing about you |
| My location | Cloudflare Worker (`*.workers.dev`) | **Cloudflare only** | nothing else about you |
| Windows / terminal / extension fallback | Open-Meteo (`api.open-meteo.com`) | Open-Meteo | a place's coordinates (only if the app has to ask Open-Meteo directly) |

**Nothing else.** No telemetry, no crash reports, no update checks, no fonts or images from other sites.

---

## The Worker: no data stored, and the developer can't see you

- **Stores nothing.** It has no database and no storage, and its code never writes anything down.
- **Keeps no logs.** Workers Logs are turned off, so no requests are recorded, now or later.
- **E_DX can't see players.** Cloudflare's dashboard only gives the owner totals such as request and error counts. No IP addresses, no locations.
- **Honest caveat:** Cloudflare offers Worker owners a live debugging view of requests while they happen. Nothing from it is saved, and E_DX doesn't use it on this Worker.
- **Your IP stays with Cloudflare.** Open-Meteo only ever gets the coordinates of a ~11 km square.
- **Cached by area, not by person:** per ~11 km square, for 15 minutes.

Full details and a who-sees-what table: [My Location Worker → Privacy](My-Location-Worker#privacy-no-data-is-stored-and-e_dx-cant-see-who-you-are).

**Don't want to rely on anyone?**
- **Turn it off:** clear **Location Url** on your board; it then uses only the time-zone match, which never leaves the device.
- **Or run your own:** [deploy your own Worker](My-Location-Worker#run-your-own-about-10-minutes-free-no-coding).

---

## In VRChat

- **No syncing:** the board syncs nothing. Your place and units are yours alone and never sent to other players.
- **Default settings:** VRChat only loads text from trusted sites. GitHub Pages is trusted, so with default settings the board only ever contacts GitHub.
- **Untrusted URLs off:** "My location" isn't requested at all. The board uses your device's clock offset, which never leaves your game.
- **Rich text off:** Unity rich text is turned off on every text field, so a place name containing tags like `<size=500>` can't mess up the board.
- **Local-only buttons:** they can only be triggered by your own clicks, never by other players over the network.

---

## How each app handles incoming data

**Every board:**
- **Checks types:** every value must be the right type (text where text is expected, a number where a number is). Anything else is shown as blank or "–".
- **Weather types:** an unknown weather type gets the neutral cloud colour.

**The Windows and Linux apps also:**
- **Clean all text:** control characters and text-direction overrides are removed, and each text is cut to a sensible length.
- **Check numbers:** they must be real, finite numbers (no NaN or infinity) and not absurdly large. UTC offsets must be whole minutes within ±15 hours.

**Each app adds its own protection:**

| App | Protections |
|---|---|
| **VRChat board** | **Rich text off** on every text field, so tags like `<size=500>` show as plain text. **Fixed text boxes,** so long text is clipped and can't spill out. **No syncing,** and its buttons only respond to your own clicks. |
| **Windows app** | **The page's Content-Security-Policy:** only its own script (pinned by SHA-256), and only the 3 weather hosts. The page gets **no access to your PC** (no Tauri commands, files or shell). **Navigation lock:** the window can only show the board, and new windows are blocked. **Links** open in your browser, https only. The friendly error box replaces silent crashes. |
| **Edge-window app** | The same CSP. A 15 s timeout, a 256 KB reply limit, no redirects. Its own Edge profile with extensions off. The shortcut script checks the page's fingerprint and that Edge is signed by Microsoft. The script can be signed as EDX_X11 and run under `AllSigned`. |
| **Browser extension** | Permissions are only **storage** and **alarms**: **no access to the websites you visit**. The same page and checks as the Windows app, and a Content-Security-Policy that allows only the 3 weather hosts. In Firefox, **My location** is an optional permission Firefox asks for first, and the extension declares it collects nothing unless you allow it. See [Browser Extension](Browser-Extension). |
| **Linux terminal** | HTTPS only, no redirects, a timeout and a size limit. **Terminal escape codes are stripped,** so bad data can't control your terminal. |
| **Classic checker** | Your OpenWeatherMap key stays in `api_key.txt` or an environment variable, and `.gitignore` keeps it out of git. |

---

## Downloads and builds

- **Built on GitHub,** from the public source, by the workflows in `.github/workflows/`.
- **`SHA256SUMS`** with every release lets you check each download.
- **The VCC package zip** is byte-for-byte reproducible: build it yourself and you get the same SHA-256 as the listing.
- **The Windows app is tested on a real Windows machine** for every build, and releases only ship tested builds.
- **Not signed with a paid certificate.** Windows may warn once. You can [sign your own copy](Building-the-Windows-App#sign-your-build).

---

## Reporting a security problem

Please **don't post a working exploit publicly**. Instead:
- open an [issue](https://github.com/Edx-X11/E_DX-s-weather-script/issues) that says there's a problem, without the details, **or**
- message **E_DX** on Discord (username **E_DX**).
