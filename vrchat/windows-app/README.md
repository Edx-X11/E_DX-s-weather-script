# EDX Live Weather for Windows (.exe and .msi) and macOS

> The Mac app is built from this folder too, with `npm run build:mac`. See the wiki's [Mac App](https://github.com/Edx-X11/E_DX-s-weather-script/wiki/Mac-App) page. The rest of this page is about Windows.

The same live weather board as the VRChat world board, as a real installable Windows app.

- **What it is:** a small native app built with [Tauri](https://tauri.app/). It shows the board in **WebView2**, the web view built into Windows 10 and 11, so it doesn't bundle a whole browser. The download is a few MB.
- **Same board everywhere:** it shows exactly the same page as the Edge version in [`../desktop-app`](../desktop-app/). The build copies `desktop-app/index.html` in, so there's only one copy to edit.
- **Open source:** GNU GPL v3.0, by EDX_X11. Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0).

---

## Install

Download one of these from the **[latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)**:

| File | Pick it if… |
|---|---|
| `EDX-Live-Weather_<version>_x64-setup.exe` | **You just want it.** Installs for your account only, no admin needed, adds a Start menu entry and an uninstaller. |
| `EDX-Live-Weather_<version>_x64.msi` | You want it for every account on the PC, or you deploy software with Intune, Group Policy or similar. Needs admin. |
| `EDX-Live-Weather_<version>_x64_portable.exe` | You don't want to install anything. Put it anywhere (a USB stick works) and double-click it. |

### "Windows protected your PC"

The app isn't signed with a paid code-signing certificate, so Windows SmartScreen may warn you the first time. To run it, click **More info → Run anyway**.

- Check the download first if you like: compare its SHA-256 with `SHA256SUMS` from the same release. In PowerShell: `Get-FileHash .\EDX-Live-Weather_1.0.0_x64-setup.exe`
- If you'd rather have a signed copy, [sign it yourself](#sign-your-build-as-edx_x11-or-yourself) or [build it yourself](#build-it-yourself).

### Requirements

- **Windows 10 or 11, 64-bit.**
- **WebView2 Runtime:** already part of Windows 11 and up-to-date Windows 10. If it's missing, the installers download it for you. The portable `.exe` needs it already installed (get it from Microsoft's [WebView2 page](https://developer.microsoft.com/microsoft-edge/webview2/) if needed).

### Using it

- The window works like the VRChat board: 6 place buttons, **My location**, **Refresh** and **°C/°F**.
- Resize the window freely: the board scales to fit.
- Your place and units are remembered between runs.
- The **Open-Meteo.com** credit link opens in your normal browser. The app window itself can never be sent to another website.

### Uninstall

- **setup.exe install:** Settings → Apps → **EDX Live Weather** → Uninstall.
- **MSI install:** the same, or `msiexec /x EDX-Live-Weather_1.0.0_x64.msi`.
- **Portable:** delete the `.exe`.
- To also delete your saved place and units: delete `%LOCALAPPDATA%\com.edx-x11.liveweather`.

---

## Build it yourself

You can build your own copy of the app from this folder, change it, and share it under the GPL.

### What you need (once)

| Tool | Get it | Why |
|---|---|---|
| **Windows 10 or 11** | | Windows installers can only be built on Windows |
| **Microsoft C++ Build Tools** | [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/): tick **Desktop development with C++** | Rust needs Microsoft's linker on Windows |
| **Rust** | [rustup.rs](https://rustup.rs/): run `rustup-init.exe` and accept the defaults | Compiles the app |
| **Node.js 18 or newer** | [nodejs.org](https://nodejs.org/) (LTS) | Runs the Tauri build tool |
| **WebView2 Runtime** | Already on most PCs | Shows the board |
| **Git** (optional) | [git-scm.com](https://git-scm.com/) | To clone the repo |

Tauri's own guide has screenshots of each step: [Tauri prerequisites for Windows](https://v2.tauri.app/start/prerequisites/).

### Build

In PowerShell or Command Prompt:

```powershell
git clone https://github.com/Edx-X11/E_DX-s-weather-script.git
cd E_DX-s-weather-script\vrchat\windows-app
npm install
npm run build
```

The first build takes a few minutes (it compiles Tauri). Later builds are much faster. You get:

| File | Where |
|---|---|
| The app itself | `src-tauri\target\release\edx-live-weather.exe` |
| MSI installer | `src-tauri\target\release\bundle\msi\` |
| Setup .exe installer | `src-tauri\target\release\bundle\nsis\` |

To try changes without making installers: `npm run dev` opens the app straight away.

### Build it on GitHub instead (no tools on your PC)

1. Fork the repo on GitHub.
2. In your fork, open **Actions** and enable workflows if asked.
3. Run **Build weather apps** (or push a change under `vrchat/`).
4. Open the finished run. The `.exe` and installers are under **Artifacts → EDX-Live-Weather-Windows-App**.

### Make it your own

| To change… | Edit | Notes |
|---|---|---|
| **The board itself** (layout, colours, text) | `../desktop-app/index.html` | Then run `python3 vrchat/build.py windows` from the repo root: it updates the page's security fingerprints. Rebuild the app afterwards. |
| **Where the weather comes from** | `WORKER` and `PAGES` in `../desktop-app/index.html`, **and** the hosts in its `Content-Security-Policy` line | The page can only talk to hosts listed in its CSP. See *Running your own copy* in the main README. |
| **The app name, window title or size** | `src-tauri/tauri.conf.json` (`productName`) and `src-tauri/src/main.rs` (`.title`, `.inner_size`) | |
| **The icon** | Replace the files in `src-tauri/icons/` | Or run `npx tauri icon your-icon.png` to make every size from one 1024×1024 PNG. |
| **The version** | `version` in `src-tauri/tauri.conf.json` and `src-tauri/Cargo.toml` | MSI versions must be numbers only, like `1.2.0`. |

> **If you share your own build, give it its own identity** so it doesn't replace or clash with EDX Live Weather on people's PCs. In `src-tauri/tauri.conf.json`, change:
> - `identifier` (for example `com.yourname.weather`)
> - `bundle.windows.wix.upgradeCode` to a new GUID (PowerShell: `[guid]::NewGuid()`)
> - `productName` and `publisher`

### Sign your build (as EDX_X11, or yourself)

Signing stops your copy being changed without Windows noticing. A self-made certificate is only trusted on PCs where it's installed, so it removes SmartScreen warnings for you, not for everyone. Removing them for everyone needs a certificate from a certificate authority.

If you've already run `Sign App.cmd` from the Edge version, your PC has the **EDX_X11** certificate. Sign the app with it in PowerShell:

```powershell
$cert = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert | Where-Object Subject -eq "CN=EDX_X11" | Select-Object -First 1
Set-AuthenticodeSignature -FilePath .\src-tauri\target\release\edx-live-weather.exe -Certificate $cert -TimestampServer "http://timestamp.digicert.com"
```

Use the same command on the `.msi` and setup `.exe` to sign those too. Sign the app `.exe` **before** you build the installers if you want the installed copy signed: run `npm run build`, sign, then run `npx tauri bundle`.

---

## How it's made (for the curious)

| File | What it does |
|---|---|
| `copy-page.mjs` | Copies `../desktop-app/index.html` into `dist/` before every build |
| `src-tauri/src/main.rs` | Opens the window and adds two rules: the window can't leave the board, and links open in your browser (https only) |
| `src-tauri/tauri.conf.json` | The app name, version, icons and installer settings |
| `src-tauri/Cargo.toml` | Rust settings: Tauri 2 and the opener plugin, with a small, optimised release build |

**Security:**
- **The page's own Content-Security-Policy still applies.** It allows only the page's own script (pinned by its SHA-256) and the three weather hosts.
- **The page gets no access to your PC.** It has no Tauri commands, no file access and no shell.
- **Navigation is locked:** the window can't be sent to another site, and new windows are blocked.
- **No tracking.** It sends no analytics and no crash reports.
