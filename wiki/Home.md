# EDX Live Weather wiki

**Live weather for VRChat worlds, the Windows desktop, the Linux terminal and your browser's toolbar.** Free and open source (GPL-3.0), made by **EDX_X11**.

This wiki is the full manual. If you only want something running in two minutes, the [README](https://github.com/Edx-X11/E_DX-s-weather-script#readme) has a Quick start. Come here when you want every detail.

---

## Start here

> 💗 **PEACE OF MIND FOR YOU, THE USER <3 ----> [Security and Privacy](Security-and-Privacy)**
> No accounts, no tracking, nothing about you stored, and E_DX can't see your IP address or location.

| I am… | Read |
|---|---|
| **A world creator** who wants a weather board in my VRChat world | [VRChat World Setup](VRChat-World-Setup) → [Board Settings](Board-Settings) |
| **A VRChat player** who sees the board in someone's world | [For VRChat Players](For-VRChat-Players) |
| **On Windows** and want it on my desktop | [Windows App](Windows-App) (or [Windows Edge-Window App](Windows-Edge-Window-App)) |
| **On Linux** and want it in my terminal | [Linux Terminal App](Linux-Terminal-App) |
| **In my browser** (Chrome, Edge, Brave, Opera or Firefox) | [Browser Extension](Browser-Extension) |
| **A developer** who wants to change or host it myself | [How It Works](How-It-Works) → [Running Your Own Copy](Running-Your-Own-Copy) → [Building From Source](Building-From-Source) |
| **Stuck** | [Troubleshooting](Troubleshooting) and [FAQ](FAQ) |

---

## What EDX Live Weather is

The same weather board, everywhere you'd want it:

| Part | Runs on | Get it |
|---|---|---|
| **VRChat weather board** | VRChat worlds (PC and, untested, Quest) | [VCC listing](https://edx-x11.github.io/E_DX-s-weather-script/), `.unitypackage` or folder zip |
| **Windows app** | Windows 10 / 11 | setup `.exe`, `.msi` or portable `.exe` (from release 1.0.1) |
| **Mac app** | macOS 11 or newer | `.dmg` (from release 1.2.0) |
| **Windows Edge-window app** | Windows 10 / 11 | `EDX-Weather-Windows.zip` |
| **Linux terminal app** | any Linux, also macOS | `edx-weather-linux.tar.gz` |
| **Browser extension** | Chrome, Edge, Brave, Opera, Firefox 140+ | `edx-live-weather-<version>-chrome.zip`, or `-firefox.xpi` (from release 1.1.0) |
| **Classic weather checker** | Linux, Windows, macOS | the Python scripts in the repo root |

Everything except the VCC listing is on the **[latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)**.

**Every board shows the same things:**
- the current temperature and feels-like temperature
- humidity and wind speed
- a description of the weather ("Light rain", "Clear sky" and so on)
- today's high and low
- the place's local time
- a 3-day forecast
- colours that follow the weather: sunny orange, night purple, rain blue, storm red, and so on

**And has the same controls:**
- **6 place buttons:** Glasgow, London, New York, Tokyo, Sydney and Los Angeles
- **My location:** the weather where you are
- **Refresh:** loads the newest data
- **°C / °F:** switches the units

The look is called **Blood Moon**: dark wine-red panels with soft pink text. The Windows apps and the browser extension also have a light version, **Rose Dawn**, which follows your computer's light or dark setting (from release 1.1.2); the VRChat board stays dark.

---

## All pages

**Using it**
- [VRChat World Setup](VRChat-World-Setup): install, add the board, test and upload
- [Board Settings](Board-Settings): every Inspector setting, explained
- [EDX Assets Menu](EDX-Assets-Menu): every menu item in Unity
- [For VRChat Players](For-VRChat-Players): what players see, and Allow Untrusted URLs
- [Windows App](Windows-App): the installable `.exe` / `.msi`
- [Windows Edge-Window App](Windows-Edge-Window-App): the original zip version, signing as EDX_X11
- [Linux Terminal App](Linux-Terminal-App): install, keys and options
- [Browser Extension](Browser-Extension): Chrome, Edge, Brave, Opera and Firefox, the toolbar badge and My location
- [Classic Weather Checker](Classic-Weather-Checker): the original Python app

**How it works**
- [How It Works](How-It-Works): the big picture
- [Weather Data Format](Weather-Data-Format): every field in `weather.json`
- [Places and Time Zones](Places-and-Time-Zones): the 48 places and the time-zone fallback
- [My Location Worker](My-Location-Worker): the Cloudflare Worker, and setting up your own
- 💗 [Security and Privacy](Security-and-Privacy): **peace of mind for you, the user <3**

**Making it your own**
- [Running Your Own Copy](Running-Your-Own-Copy): forks, your own data and Worker
- [Building From Source](Building-From-Source): `build.py` and every build target
- [Building the Windows App](Building-the-Windows-App): compiling your own `.exe` / `.msi`
- [Releases and Versions](Releases-and-Versions): making a release and a new VCC version
- [Contributing](Contributing)

**Help**
- [Troubleshooting](Troubleshooting)
- [FAQ](FAQ)
- [Credits and Licence](Credits-and-Licence)
