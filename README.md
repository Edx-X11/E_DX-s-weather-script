# EDX Live Weather: Multi-Platform (VRChat, Windows, macOS and Linux)

**Live weather for VRChat worlds, your Windows or Mac desktop, your Linux terminal and your browser's toolbar**, plus the original Python weather checker.

[![Latest release](https://img.shields.io/github/v/release/Edx-X11/E_DX-s-weather-script?filter=weatherboard-*&label=release&color=c46b78)](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)
[![Open source: GPL-3.0](https://img.shields.io/badge/open%20source-GPL--3.0-c46b78)](LICENSE)
![Platforms: VRChat, Windows, macOS, Linux](https://img.shields.io/badge/platforms-VRChat%20%7C%20Windows%20%7C%20macOS%20%7C%20Linux-6694d9)
![Unity 2022.3.22f1](https://img.shields.io/badge/Unity-2022.3.22f1-9e8c99)
![VRChat Worlds SDK 3.10.4+](https://img.shields.io/badge/VRChat%20Worlds%20SDK-3.10.4%2B-e7a3ad)
[![Add to VCC](https://img.shields.io/badge/VCC-Add%20to%20VCC-c46b78)](https://edx-x11.github.io/E_DX-s-weather-script/)

![The weather board](vrchat/docs/weather-board-mockup.png)
*artistic mockup of the board, drawn from its real layout*

This project is **free and open source** under the [GNU General Public License v3.0](LICENSE). You're welcome to use it, study it, change it and share it. Changed versions you distribute must stay open source under the same licence. It's free, and it stays free: no paid tiers, no ads, no tracking.

## Quick start

| I want it… | Do this |
|---|---|
| **In my VRChat world** | Click **[Add to VCC](https://edx-x11.github.io/E_DX-s-weather-script/)**, add **EDX Live Weather Board** to your world project, then drag `EDX Weather Board.prefab` into your scene. [Full steps](#setup-vrchat-world-unity) |
| **On my Windows desktop** | Download `EDX-Live-Weather_<version>_x64-setup.exe` from the **[latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)** and run it. No admin needed. [Full steps](#setup-windows-desktop-app) |
| **On my Mac** | Download `EDX-Live-Weather_<version>_mac.dmg` from the **[latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)** (1.2.0 or newer), open it and drag the app to Applications. [Full steps](#setup-mac-app) |
| **In my browser** | Download the extension for your browser from the **[latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)**. [Full steps](#setup-browser-extension) |
| **In my Linux terminal** | Download `edx-weather-linux.tar.gz` from the **[latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)**, then `tar -xzf edx-weather-linux.tar.gz && cd edx-weather && ./install.sh`. [Full steps](#setup-linux-terminal-app) |

Like it? A ⭐ on the repo helps other people find it.

---

## Contents

- [Quick start](#quick-start)

- [What's in here](#whats-in-here)
- [How it works](#how-it-works)
- [Setup: VRChat world (Unity)](#setup-vrchat-world-unity)
- [Setup: Windows desktop app](#setup-windows-desktop-app)
- [Setup: Mac app](#setup-mac-app)
- [Setup: Linux terminal app](#setup-linux-terminal-app)
- [Setup: browser extension](#setup-browser-extension)
- [Setup: classic Python weather checker](#setup-classic-python-weather-checker)
- [Running your own copy (forks)](#running-your-own-copy-forks)
- [Building from source](#building-from-source)
- [Security and privacy](#security-and-privacy)
- [Troubleshooting](#troubleshooting)
- [Project layout](#project-layout)
- [Contributing](#contributing)
- [Licence and credits](#licence-and-credits)

What's new: see [CHANGELOG.md](CHANGELOG.md).

---

## What's in here

| Part | Runs on | What it is | Download |
|---|---|---|---|
| **VRChat weather board** | VRChat worlds (Unity) | A live weather board for your world, with a one-click Unity setup tool | **VCC package** `com.edx-x11.weatherboard`, or `EDX-WeatherBoard.unitypackage` |
| **Windows app** | Windows 10 / 11 | The same board as a real installable app (`.exe` / `.msi`) | `EDX-Live-Weather_<version>_x64-setup.exe`, `.msi` or portable `.exe` |
| **Mac app** | macOS 11 or newer, Apple silicon and Intel | The same board in its own window | `EDX-Live-Weather_<version>_mac.dmg` |
| **Edge-window app** | Windows 10 / 11 | The original: the board in an Edge app window, signable as EDX_X11 | `EDX-Weather-Windows.zip` |
| **Terminal app** | Linux (any distro), also macOS | The same board drawn in your terminal | `edx-weather-linux.tar.gz` |
| **Browser extension** | Chrome, Edge, Brave, Opera, Firefox | The same board in a toolbar popup, with the temperature on the button | `edx-live-weather-<version>-chrome.zip`, `-firefox.xpi` or `-firefox.zip` |
| **Classic weather checker** | Linux, Windows, macOS | The original Python app (PyQt5 window plus terminal version) using OpenWeatherMap | this repo's root |

All three boards share the same look, places and data:
- the current temperature, feels-like, humidity and wind
- today's high and low, and the place's local time
- a 3-day forecast, with colours that follow the weather
- 6 place buttons, plus **My location**, **Refresh** and **°C/°F**

**Where to download:**
- **[Latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)**: every download in one place, with a `SHA256SUMS` file to check them against.
- **VRChat:** the easiest way is the VCC listing (see [Install with VCC](#install-with-vcc-recommended)).
- **Test builds:** every change to `vrchat/` is built under **[Actions](../../actions/workflows/build-apps.yml) → Build weather apps → the latest run → Artifacts**. You can also build everything yourself (see [Building from source](#building-from-source)).

---

## How it works

```
                        every 30 min
 vrchat/cities.txt ──► GitHub Actions ──► GitHub Pages: weather.json ──┐
                      (Open-Meteo, or                                  │  48 places, 3-day forecasts
                       OpenWeatherMap)                                 ▼
                                                    ┌──► VRChat board (Udon)
 player / you ──► Cloudflare Worker ──► Open-Meteo  ├──► Windows desktop app
                  ("My location":                   └──► Linux terminal app
                   area from IP)
```

**Why a GitHub Action instead of calling a weather API from the world?** VRChat worlds have three limits:
- **Fixed addresses:** Udon can't build web addresses while the world runs.
- **No secrets:** any API key inside a world can be read by anyone.
- **Trusted sites only:** VRChat loads text only from trusted sites, unless each player turns on *Allow Untrusted URLs*. GitHub Pages (`*.github.io`) is on that trusted list.

So GitHub fetches the weather on a schedule and publishes one small file, and the world only reads that file.

**"My location"** uses a tiny free Cloudflare Worker. Cloudflare works out the visitor's approximate area from their IP address, and the Worker returns that area's weather. It stores nothing.

- **If "My location" can't work** (a VRChat player with untrusted URLs off, or the Worker down), the board opens the place whose **time zone matches the player's clock**. The 48 places cover every time zone in use, and the worst gap is 30 minutes.

---

## Setup: VRChat world (Unity)

### Requirements

| What | Version | Notes |
|---|---|---|
| **Unity** | **2022.3.22f1** exactly | VRChat's supported editor. **Do not use Unity 6** for world projects: VRChat's player app runs on Unity 6, but creators must still build with 2022.3.22f1. Check [VRChat's current Unity version page](https://creators.vrchat.com/sdk/upgrade/current-unity-version/) before a new setup. |
| **VRChat Worlds SDK** | **3.10.4 or newer** (tested against 3.10.6) | `com.vrchat.worlds`. 3.10.4 is needed because the board uses its `IUdonEventReceiver` change for web loading. |
| **UdonSharp** | comes with the Worlds SDK | Nothing extra to install |
| **Project manager** | [VRChat Creator Companion (VCC)](https://vrchat.com/home/download) or [ALCOM](https://vrc-get.anatawa12.com/en/alcom/) | Either one installs the right Unity version and SDK, and can install this board as a package |
| Other packages | none | The board uses only Unity UI and the SDK |

### Install with VCC (recommended)

The board is a VPM package, `com.edx-x11.weatherboard`, so VCC or ALCOM installs and updates it like any other VRChat package.

1. **Add the E_DX listing, once.** With VCC (or ALCOM) open, do one of these:
   - Open **[edx-x11.github.io/E_DX-s-weather-script](https://edx-x11.github.io/E_DX-s-weather-script/)** and click **Add to VCC**.
   - In VCC, go to **Settings → Packages → Add Repository** and paste:
     ```
     https://edx-x11.github.io/E_DX-s-weather-script/vpm.json
     ```
2. **Make a world project.** Create a new **World** project, or pick an existing one, and make sure **VRChat SDK - Worlds** is 3.10.4 or newer.
3. **Add the package.** In the project's **Manage Project** page, find **EDX Live Weather Board** and click **+**. VCC also adds or updates the Worlds SDK if needed.
4. **Open the project in Unity.** The package copies the board's scripts into `Assets/EDX Assets/Weather Board/` and shows a "weather board is installed" message.
   - It does this because UdonSharp compiles scripts under `Assets/` with no extra setup. They keep the same file IDs as the `.unitypackage`, so the two install methods are interchangeable.
5. Continue from **step 3** below.

**Updating:** update the package in VCC. The new scripts are copied in automatically, and if you edited the board's scripts, your versions are backed up to `Assets/EDX Assets/Weather Board/Backup~/` first. **EDX Assets → Weather Board → Reinstall Board Scripts** does the copy by hand.

**Removing:** remove the package in VCC, then delete `Assets/EDX Assets/Weather Board/`.

### Install with the .unitypackage (alternative)

1. **Make a world project.** In VCC or ALCOM, create a new **World** project, or open an existing one, then update the **VRChat SDK - Worlds** package to 3.10.4 or newer.
2. **Import the board.** Download `EDX-WeatherBoard.unitypackage` from the [latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest). With the project open in Unity, double-click it, or drag it into the Project window. Then click **Import**. The files go to `Assets/EDX Assets/Weather Board/`.

### Install by dragging the folder in (always works)

If a package won't import, this skips Unity's package importer completely.

1. Download `EDX-Assets-folder.zip` from the [latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest) and unzip it. You get a folder called **`EDX Assets`**.
2. In Unity, drag that **`EDX Assets`** folder from File Explorer onto **Assets** in the Project window.
3. You should now see `Assets/EDX Assets/Weather Board/` in the Project window.

### Then, any way you installed

3. **Wait for UdonSharp to compile.** The board comes with a ready-made prefab, **`Assets/EDX Assets/Weather Board/EDX Weather Board.prefab`**, and its Udon program. If either is missing or out of date, the setup tool rebuilds it by itself; watch the Console for `[EDX Assets]` lines.
   A new **EDX Assets** menu appears in Unity's top menu bar, next to Window and Help. It holds everything for E_DX's assets.
4. **Add a board.** Any of these works:
   - **Drag** `EDX Weather Board.prefab` from the Project window into your scene. That's all.
   - Choose **EDX Assets → Weather Board → Create Weather Board**.
   - Right-click in the Hierarchy and choose **EDX Assets → Weather Board**.

   All three give you a linked copy of the prefab, so prefab updates reach every board in your scenes.
   - It appears in front of the Scene camera, 1.8 m × 1.2 m.
   - Move or rotate it where you like. Its back (blue +Z arrow) should face away from players.
   - Scale the whole object to resize it.
5. **Test it.** Press **Play**, which uses ClientSim (it comes with the SDK), and the live weather loads. For a real test, use **VRChat SDK → Build & Test**.
6. **Upload.** Upload as normal from the VRChat SDK Control Panel.

### Board settings (Inspector → EDXWeatherBoard)

| Setting | Default | What it does |
|---|---|---|
| Weather Url | `https://edx-x11.github.io/E_DX-s-weather-script/weather.json` | The published weather data |
| Location Url | `https://edx-weather.m-simpson-unix.workers.dev/` | The "My location" Worker. Clear it to use the time-zone match only. |
| Refresh Minutes | 15 | How often each player reloads. The data itself changes every 30 minutes. |
| Start Near Me | on | Opens on the player's own area (or their time zone) when they join |
| Use Fahrenheit | off | The starting unit. Each player can switch it. |
| Colours | Blood Moon | The accent colour for each kind of weather, and the button colours |

### What players see

| Player | "My location" shows |
|---|---|
| **Allow Untrusted URLs on** | Their own town or region. A small line on the board says it came from their IP address. |
| **Allow Untrusted URLs off** (VRChat's default) | The place in their time zone. A message tells them where the setting is (**Settings → Comfort & Safety**); after turning it on, they press **My location**. |

**The board isn't synced:** each player picks their own place and units, so there's no network traffic and nothing to break for late joiners. It works in public instances too.

> **Not tested yet:** Quest/Android. The board uses only standard Unity UI and Udon string loading, which both work on Quest, but it hasn't been tried on one yet.

---

## Setup: Windows desktop app

There are two Windows versions. They show exactly the same board; pick one.

| | **Windows app** (recommended) | **Edge-window app** (the original) |
|---|---|---|
| What you download | a setup `.exe`, an `.msi` or a portable `.exe` | a zip of a page and scripts |
| Installs like | any Windows program, with an uninstaller | a shortcut that opens Edge in app mode |
| Signed | not by a paid certificate (SmartScreen may warn once) | signed on your PC as EDX_X11 by `Sign App.cmd` |
| Build your own | yes, see [`vrchat/windows-app`](vrchat/windows-app/README.md) | nothing to build |

### Windows app (.exe / .msi)

1. Download from the **[latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)**:
   - **`EDX-Live-Weather_<version>_x64-setup.exe`**: installs for just you, no admin needed. The easy choice.
   - **`EDX-Live-Weather_<version>_x64.msi`**: installs for every account on the PC (needs admin).
   - **`EDX-Live-Weather_<version>_x64_portable.exe`**: no install, run it from anywhere.
2. Run it. If Windows says **"Windows protected your PC"**, click **More info → Run anyway**. That appears because the app isn't signed with a paid certificate. You can check the file against `SHA256SUMS` first.
3. Open **EDX Live Weather** from the Start menu.

To uninstall: **Settings → Apps → EDX Live Weather → Uninstall**. Full guide, including building and signing your own copy: [`vrchat/windows-app/README.md`](vrchat/windows-app/README.md).

### Edge-window app (EDX-Weather-Windows.zip)

#### Requirements

- **Windows 10 or 11.**
- **Microsoft Edge,** which comes with Windows. The app opens in Edge's app mode, a window of its own with no tabs or address bar.
- Nothing to install. No admin rights needed.

#### Steps

1. **Download** `EDX-Weather-Windows.zip` from the [latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest) and unzip it somewhere permanent, for example `Documents\EDX Weather`.
2. **Sign it as EDX_X11 (recommended, once):** double-click **`Sign App.cmd`**. Windows asks you to trust "EDX_X11": choose **Yes**. This:
   - creates a code-signing certificate on your PC (its private key can't be copied off the PC)
   - signs the app's script
   - from then on, makes Windows refuse the script if anyone changes it
3. **Install:** double-click **`Create Shortcut.cmd`**. It puts **E_DX Weather** on your Desktop and in the Start menu.
4. **Pin it (optional):** open it, right-click its taskbar icon and choose **Pin to taskbar**.

**Light or dark:** the app follows Windows' light or dark setting (Rose Dawn or E_DX Rose); the sun/moon button next to °C switches it.

**Your choices are remembered:** the place you picked, your units and your theme are kept in the app's own Edge profile. To uninstall, delete the shortcuts, the folder and `%LOCALAPPDATA%\EDX_X11\EDX Weather`.

> The EDX_X11 certificate is self-made, so it's trusted on your PC only. If you share the app, other people's Windows shows "unknown publisher" unless they import `EDX_X11.cer`. Removing that warning for everyone needs a paid certificate from a certificate authority.

More detail: [`vrchat/desktop-app/README.md`](vrchat/desktop-app/README.md).

---

## Setup: Mac app

For **macOS 11 or newer**, on Apple silicon and Intel. It comes with release 1.2.0 and newer.

1. Download `EDX-Live-Weather_<version>_mac.dmg` from the **[latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)** and open it.
2. Drag **EDX Live Weather** onto **Applications**.
3. Open it. The first time, macOS says it can't check the app, because it isn't signed with a paid Apple certificate. Press **Done**, then open **System Settings → Privacy & Security**, scroll down and press **Open Anyway**. You only do this once. You can check the file against `SHA256SUMS` first.

It follows your Mac's light or dark setting, and the sun/moon button switches it. Your place, units and theme are remembered. To uninstall, drag the app to the Bin.

It's built from the same code as the Windows app: see [`vrchat/windows-app`](vrchat/windows-app/README.md).

---

## Setup: Linux terminal app

### Requirements

- **Python 3.8 or newer,** with no extra packages. Arch: `sudo pacman -S python`.
- **A terminal:** any terminal works. Full colour shows in terminals that support truecolor, such as Konsole, kitty, GNOME Terminal and Alacritty. Others get a 256-colour version.

### Steps

Download `edx-weather-linux.tar.gz` from the [latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest), then:

```bash
tar -xzf edx-weather-linux.tar.gz
cd edx-weather
./install.sh                    # just you: ~/.local/bin/edx-weather
# or: sudo ./install.sh --system   (everyone: /usr/local/bin)
```

| Command | What it does |
|---|---|
| `edx-weather` | Live board. Keys: **1-6** pick a place, **m** My location, **r** Refresh, **u** °C/°F, **q** Quit |
| `edx-weather --once` | Prints once and exits. Add it to `~/.bashrc` to see the weather in every new terminal, for example under gromfetch. |
| `edx-weather Tokyo` / `edx-weather 4` | Shows that place |
| `edx-weather me -f` | Shows your location in °F |
| `NO_COLOR=1 edx-weather --once` | Prints without colours |
| `./install.sh --uninstall` | Removes it |

Your settings are kept in `~/.config/edx-weather/settings.json`. More detail: [`vrchat/terminal/README.md`](vrchat/terminal/README.md).

---

## Setup: browser extension

The board in your browser's toolbar. Click the button for the full board; the button itself shows the temperature of the place you picked, refreshed every 30 minutes and coloured like the board's accent bar.

### Chrome, Edge, Brave and Opera

1. Download `edx-live-weather-<version>-chrome.zip` from the **[latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)** and unzip it somewhere it can stay.
2. Open the extensions page (`chrome://extensions`, `edge://extensions`, `brave://extensions` or `opera://extensions`) and turn on **Developer mode**.
3. Click **Load unpacked** and choose the unzipped folder.
4. Pin **EDX Live Weather** from the puzzle-piece menu so it stays on the toolbar.

### Firefox (140 or newer)

- **Signed version (when the release has one):** open `edx-live-weather-<version>-firefox.xpi` in Firefox (drag it onto a Firefox window) and click **Add**. It stays installed and Firefox keeps it.
- **Unsigned version, for trying it out:** open `about:debugging#/runtime/this-firefox`, click **Load Temporary Add-on…** and choose `edx-live-weather-<version>-firefox.zip`. Firefox removes it when it closes.

In Firefox, **My location** is optional: the first time you click it, Firefox asks whether to let the extension send your request to the location server. You can change this later in the extension's options.

### Settings

Right-click the toolbar button → **Options** (Firefox: **Manage Extension → Preferences**) to turn the temperature badge off or, in Firefox, change the location permission.

### What it can reach

The extension asks for no website access, only storage and a 30-minute timer. Its Content Security Policy lets it connect only to the three weather services the board already uses (see [Security and privacy](#security-and-privacy)). The popup is built from the same `desktop-app/index.html` as the Windows apps, so it has the same checks on every value it shows.

---

## Setup: classic Python weather checker

The original app: add places, pick one, see its weather. It comes in two versions:
- `weather_checker_gui.py`: a PyQt5 window
- `weather_checker.py`: a terminal version

It uses [OpenWeatherMap](https://openweathermap.org/), so it needs a free API key.

### 1. Get an API key

Sign up at [openweathermap.org](https://home.openweathermap.org/users/sign_up) and copy your API key. New keys can take an hour or two to start working. Then do **one** of these:

- Put the key in a file called `api_key.txt` next to the scripts. This also works when you start the app from the menu.
- Set it in your shell: `export OPENWEATHERMAP_API_KEY=your_key_here`

### 2. Install

| System | Command |
|---|---|
| Quick (any) | `python3 install_weather_checker.py` |
| Arch Linux | `sudo pacman -S python-pyqt5 python-requests git` |
| Ubuntu / Debian | `sudo apt install python3-pyqt5 python3-requests git` |
| Fedora | `sudo dnf install python3-qt5 python3-requests git` |
| openSUSE | `sudo zypper install python3-qt5 python3-requests git` |

Then:

```bash
git clone https://github.com/Edx-X11/E_DX-s-weather-script.git
cd E_DX-s-weather-script
```

**Any system, with a virtual environment:**

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

> If you used [E_DX's Arch install script](https://github.com/Edx-X11/E_DX-s-Arch-install-Script), the classic app is already installed: run `edx-weather` or open **E_DX Weather** from the app menu.

### 3. Run

```bash
python3 weather_checker_gui.py    # window version
python3 weather_checker.py        # terminal version
```

Type places as `City` or `City,CountryCode`, for example `Glasgow` or `Paris,FR`. Saved places are kept in `locations.txt` next to the script.

---

## Running your own copy (forks)

If you fork the project, set up your own data and Worker so you aren't relying on E_DX's.

1. **Publish the weather data:**
   1. In your fork, go to **Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**.
   2. Go to **Actions → VRChat weather board data → Run workflow**.
   3. Your data is now at `https://<your-user>.github.io/<repo>/weather.json`.
   4. *(Optional)* Add a repository secret `OPENWEATHERMAP_API_KEY` to use OpenWeatherMap for current conditions.
   - GitHub pauses scheduled workflows after 60 days with no repo activity. If the "Updated" time stops moving, run the workflow by hand.
2. **Choose your places:** edit [`vrchat/cities.txt`](vrchat/cities.txt). It takes one place per line, up to 48, written as `City` or `City,CountryCode`.
   - The first 6 get buttons.
   - The rest cover the time zones for the fallback.
3. **Set up "My location":** deploy [`vrchat/location-worker/worker.js`](vrchat/location-worker/README.md) to a free Cloudflare account. The guide covers sign-up. Then turn off Workers Logs.
4. **Point the apps at your copies:**
   - **Unity board:** change **Weather Url** and **Location Url** in the Inspector.
   - **Desktop and terminal apps:** change the `WORKER` and `PAGES` constants. In the desktop app, also update the hosts in its `Content-Security-Policy`, then run `python3 vrchat/build.py windows`.

---

## Building from source

You need Python 3.8+ and nothing else.

```bash
python3 vrchat/build.py all        # or: unity | vpm | windows | linux
python3 vrchat/build.py check      # only verify the Windows security fingerprints
```

| Target | Output |
|---|---|
| `unity` | `dist/EDX-WeatherBoard.unitypackage` (built without Unity) |
| `vpm` | `dist/vpm.json` and `dist/vpm/com.edx-x11.weatherboard-<version>.zip`, the VCC listing and package. The zip is byte-for-byte reproducible, so its SHA-256 in the listing only changes when the package does. GitHub Pages publishes these automatically. |
| Windows `.exe` / `.msi` | Not built by `build.py`. Build them on Windows from [`vrchat/windows-app`](vrchat/windows-app/README.md#build-it-yourself), or let GitHub build them (the **Build weather apps** workflow). |
| `windows` | `dist/EDX-Weather-Windows.zip`. It refreshes the app's security fingerprints first, so sign it again afterwards with `Sign App.cmd`. |
| `linux` | `dist/edx-weather-linux.tar.gz` |
| `extension` | `dist/edx-live-weather-<version>-chrome.zip` and `-firefox.zip`, the browser extension. The popup is made from `desktop-app/index.html` |
| `all` | everything above, plus `dist/SHA256SUMS` |

Every push that changes `vrchat/` builds all three on GitHub, under the **Build weather apps** workflow.

### Making a GitHub release

1. Add a `## Weather Board <version>` section to [`CHANGELOG.md`](CHANGELOG.md) and push it.
2. Go to **Actions → Release weather apps → Run workflow** and type the version, for example `1.1.0`.

### Publishing the browser extension

- **Firefox, signed with every release:** sign in at [addons.mozilla.org](https://addons.mozilla.org/developers/), open **Tools → Manage API Keys**, and add the two values as repository secrets named `AMO_API_KEY` (the JWT issuer) and `AMO_API_SECRET` (the JWT secret). From then on, the release workflow asks Mozilla to sign the Firefox version (as an unlisted add-on, not shown on the store) and attaches the `.xpi`.
- **Listing on addons.mozilla.org:** submit `edx-live-weather-<version>-firefox.zip` at **Submit a New Add-on → On this site**. The extension declares its data use the way Mozilla requires: nothing by default, and **location** only when someone turns on My location.
- **Chrome Web Store** (also covers Edge, Brave and Opera users): register at the [Chrome Web Store developer dashboard](https://chrome.google.com/webstore/devconsole) (a one-time fee), upload `edx-live-weather-<version>-chrome.zip`, and fill in the privacy form. It uses storage and alarms only, and the location server sees the visitor's IP address when they use My location.

The workflow builds everything, takes the notes from the changelog, and publishes the release `weatherboard-<version>` with every download attached:
- the `.unitypackage`
- the folder zip
- the VCC package
- the Windows zip
- the Linux tarball
- `SHA256SUMS`

It refuses to overwrite a release that already exists.

### Releasing a new VCC version

1. In `vrchat/vpm/com.edx-x11.weatherboard/package.json`, raise `"version"` (for example `1.0.0` → `1.1.0`) and change the version in `"url"` to match. `build.py` stops if they disagree.
2. Push to `main`. The Pages workflow publishes the new zip and listing.
3. VCC users get the update the next time they refresh their packages.

Only the current version is listed. Users who need an older one can still use its `.unitypackage`.

---

## Security and privacy

> 💗 **Peace of mind for you, the user <3.** No accounts, no tracking, nothing about you stored, and E_DX can't see your IP address or location. The [wiki's Security and Privacy page](https://github.com/Edx-X11/E_DX-s-weather-script/wiki/Security-and-Privacy) explains every detail.

**What leaves your device:**
- **Weather requests:** requests for weather data to GitHub Pages, Open-Meteo and, for "My location", the Cloudflare Worker. Each of these sees the requester's IP address, as any website does.
- **Nothing else:** no accounts, no tracking, no analytics, and no cookies.
- **The Worker stores nothing, and E_DX can't see who you are:**
  - It has no storage and no logging, and Workers Logs are turned off, so there's no record of requests, now or later. The developer's Cloudflare dashboard only shows totals such as request counts, never IP addresses or locations.
  - It never passes your IP address on to Open-Meteo, and cached answers are shared per ~11 km area, not per person.
  - With a VPN on, "My location" is the VPN's location.
  - Honest caveat: Cloudflare offers Worker owners a live view of requests while they happen, for debugging. Nothing from it is kept, and E_DX doesn't use it.
  - The code is open source; to rely on nobody, deploy your own Worker or clear **Location Url**.

**How each app treats the data it receives:**

| App | Protection |
|---|---|
| **Every board** | Each value must be the right type (text or number). An unknown weather type gets the neutral cloud colour. |
| **VRChat board** | Unity rich text is off on every text field, so tags in the data show as plain text. Text boxes are a fixed size. |
| **Windows and Linux apps** | Text is stripped of control and text-direction characters and length-limited. Numbers must be finite and not absurd, and UTC offsets within ±15 h. |
| **Windows app** | A Content-Security-Policy allows only the page's own script (pinned by its SHA-256) and the three weather hosts. It also has a 15 s timeout, a 256 KB size cap and no redirects, and it runs in Edge's sandbox in its own profile with extensions off. The shortcut maker checks `index.html`'s fingerprint and that Edge is signed by Microsoft. The scripts can be signed as EDX_X11. |
| **Terminal app** | HTTPS only, no redirects, timeout and size cap. Terminal escape codes are stripped, so a bad reply can't control your terminal. |
| **Classic checker** | Your API key stays in `api_key.txt` or an environment variable. `.gitignore` keeps it out of git. |

Found a security problem? Please open an issue without the details, or contact E_DX on Discord (username **E_DX**). Don't post a working exploit publicly.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| **The board says "the weather list isn't published yet"** | Only happens on a fork, or if Pages is switched off. Set **Settings → Pages → Source: GitHub Actions** and run the **VRChat weather board data** workflow. |
| **VCC: "EDX Live Weather Board" isn't in the package list** | Add the listing first (see [Install with VCC](#install-with-vcc-recommended)). If you just turned on GitHub Pages, wait for the **VRChat weather board data** workflow to finish. |
| **VCC: the package added, but there's no EDX Assets menu** | Wait for Unity to finish compiling. Then check the Console for the "[EDX Assets] … installed" line, or use **Reinstall Board Scripts**. |
| **The board says "Couldn't load weather"** | Check your internet connection, then press **Refresh**. If it keeps happening, check that the [weather list](https://edx-x11.github.io/E_DX-s-weather-script/weather.json) opens in a browser. |
| **"Updated" time stops changing** | GitHub paused the schedule after 60 inactive days. Run the workflow by hand. |
| **In VRChat, the board shows my time zone's city, not my town** | Turn on **Allow Untrusted URLs** (**Settings → Comfort & Safety**), then press **My location**. |
| **"My location" shows the wrong place** | It's based on your IP address. A VPN or mobile network can place you elsewhere. |
| **Unity: "The associated script cannot be loaded"** | UdonSharp hasn't made the program asset yet. Wait for compiling to finish, then use the menu again. |
| **Unity: the menu says the program asset is still being picked up** | Wait a few seconds and try again. |
| **Unity: there's no `EDX Weather Board.prefab`** | Use **EDX Assets → Weather Board → Rebuild Weather Board Prefab**. |
| **Unity: I changed the prefab and an update replaced it** | When a new version changes the board's layout, the prefab is rebuilt. Changes you make to the board **in your scene** are kept, so make tweaks there rather than in the prefab. |
| **Unity: board buttons don't react in VRChat** | The board must stay on the **Default** layer with its **VRC Ui Shape**. The setup tool does this; moving it to the UI layer breaks clicking. |
| **Don't upgrade the project to Unity 6** | VRChat world uploads must use Unity 2022.3.22f1. |
| **Windows app: "Windows protected your PC"** | Click **More info → Run anyway**. The app isn't signed with a paid certificate. Check the file against `SHA256SUMS` from the release if you want to be sure. |
| **Windows app: it opens a blank window** | Install the WebView2 Runtime from Microsoft's WebView2 page. The installers do this automatically; the portable `.exe` doesn't. |
| **Windows: "isn't signed yet, or was changed"** | Run `Sign App.cmd` again. Updating the app changes the script, which breaks the signature. |
| **Windows: "index.html doesn't match this release"** | A file was changed or is from a different version. Download the app again. |
| **Linux: `edx-weather: command not found`** | Add `~/.local/bin` to your PATH. `install.sh` prints the line to add. |

---

## Project layout

```
E_DX-s-weather-script/
├── weather_checker_gui.py, weather_checker.py   classic app (PyQt5 / terminal)
├── install_weather_checker.py, requirements.txt
├── CHANGELOG.md, CONTRIBUTING.md, LICENSE
├── vrchat/
│   ├── cities.txt                  the places (first 6 = buttons)
│   ├── generate_weather_json.py    builds weather.json (run by GitHub Actions)
│   ├── unity/Assets/EDX Assets/Weather Board/
│   │   ├── EDXWeatherBoard.cs              the Udon board (UdonSharp)
│   │   └── Editor/EDXWeatherBoardBuilder.cs  EDX Assets → Weather Board; builds the prefab
│   ├── desktop-app/                the board page + Edge-window app and EDX_X11 signing scripts
│   ├── windows-app/                installable Windows app (.exe / .msi), built with Tauri
│   ├── terminal/                   Linux terminal app + installer
│   ├── browser-extension/          browser extension (its popup is built from desktop-app/)
│   ├── vpm/com.edx-x11.weatherboard/  the VCC package (installer + package.json)
│   ├── location-worker/            Cloudflare Worker for "My location"
│   ├── pages/                      the small status page on GitHub Pages
│   ├── build.py                    builds unity / vpm / windows / linux
│   ├── build_unitypackage.py
│   └── release_notes.py            release notes from CHANGELOG.md
└── .github/workflows/
    ├── vrchat-weather.yml          publishes weather.json + the VCC listing every 30 min
    ├── build-apps.yml              builds all three apps on every change
    └── release.yml                 publishes a GitHub release
```

---

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). In short:
- Open an issue or a pull request.
- Keep the three boards looking and behaving the same.
- Run `python3 vrchat/build.py all` before you push.

---

## Licence and credits

**EDX Live Weather** (formerly E_DX's Weather Script) is free and open-source software, © EDX_X11 (E_DX).

You can redistribute and/or modify it under the terms of the **[GNU General Public License v3.0](LICENSE)**. It's distributed in the hope that it will be useful, but **without any warranty**. See the licence for details.

**Weather data and services:**
- **[Open-Meteo](https://open-meteo.com/):** weather data by Open-Meteo.com, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The boards show this credit next to the data. Descriptions and colours are adapted from Open-Meteo's WMO weather codes.
- **[OpenWeatherMap](https://openweathermap.org/):** used by the classic checker, and optionally for current conditions on the boards.
- **[Cloudflare Workers](https://workers.cloudflare.com/)** hosts "My location", and **GitHub Pages and Actions** publish the data.

Not affiliated with or endorsed by VRChat Inc., Unity Technologies, Microsoft, Cloudflare, Open-Meteo or OpenWeatherMap. "VRChat" and "Unity" are trademarks of their owners.

Made by **[EDX_X11](https://github.com/Edx-X11)**. Questions or ideas? Find E_DX on Discord: **E_DX**.
