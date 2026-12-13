# Windows App

The installable Windows version of EDX Live Weather: a real `.exe`, with `.msi` and setup installers.

> Available from **release 1.0.1**. Until then, use the [Windows Edge-Window App](Windows-Edge-Window-App), or grab a test build from **Actions → Build weather apps → latest run → Artifacts → EDX-Live-Weather-Windows-App**.

---

## What it is

- **The same board** as the VRChat world, the Linux terminal and the Edge-window app.
- **A small native app** made with [Tauri](https://tauri.app/). It shows the board in **WebView2**, the web view built into Windows 10 and 11, instead of bundling its own browser. That's why it's only a few MB.
- **It doesn't need Edge open.** No browser profile, no shortcut scripts.

| | Size (1.0.0 build) |
|---|---|
| Portable `.exe` | about 3.3 MB |
| Setup `.exe` | about 1.2 MB |
| `.msi` | about 1.7 MB |

---

## Which file to download

From the **[latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)**:

| File | Installs for | Needs admin | Uninstaller | Best for |
|---|---|---|---|---|
| **`EDX-Live-Weather_<version>_x64-setup.exe`** | just you | **no** | yes | **most people** |
| `EDX-Live-Weather_<version>_x64.msi` | every account on the PC | yes | yes | shared PCs, IT deployment (Intune, Group Policy, `msiexec`) |
| `EDX-Live-Weather_<version>_x64_portable.exe` | nobody: no install at all | no | not needed | USB sticks, trying it out |

All three are the same app.

---

## Install

### Setup .exe (recommended)

1. Download `EDX-Live-Weather_<version>_x64-setup.exe`.
2. Double-click it.
3. If Windows shows **"Windows protected your PC"**, click **More info → Run anyway** (see [why](#windows-protected-your-pc)).
4. Follow the steps. It installs to `%LOCALAPPDATA%` and adds **EDX Live Weather** to the Start menu.
5. Open **EDX Live Weather** from the Start menu.

**Silent install** (scripts): `EDX-Live-Weather_1.0.1_x64-setup.exe /S`

### MSI

1. Download `EDX-Live-Weather_<version>_x64.msi`.
2. Double-click it and accept the admin prompt. It installs to `C:\Program Files\EDX Live Weather`.

**Silent install** (admin PowerShell):
```powershell
msiexec /i EDX-Live-Weather_1.0.1_x64.msi /qn /norestart
```

### Portable

Download `EDX-Live-Weather_<version>_x64_portable.exe`, put it anywhere, and double-click it. It needs the WebView2 Runtime already installed (it nearly always is, see below).

---

## Requirements

| What | Notes |
|---|---|
| **Windows 10 or 11, 64-bit** | ARM PCs run it through Windows' x64 emulation. |
| **WebView2 Runtime** | Part of Windows 11 and of up-to-date Windows 10. If it's missing, the setup `.exe` and `.msi` download it for you. The portable `.exe` can't, so it shows the [error box](#e_dx-stole-your-cookie) instead. |
| **Internet** | For the weather. Without it, the board says it couldn't load and retries. |

---

## Using it

- **The buttons:**
  - **The 6 place buttons:** Glasgow, London, New York, Tokyo, Sydney, Los Angeles
  - **My location:** your area, worked out from your IP address
  - **Refresh**
  - **°C/°F**
- **Resize freely:** the board scales to fit the window. The smallest size is 450 × 330.
- **Light or dark:** the board follows Windows' light or dark setting. The sun/moon button next to °C switches it; your choice is remembered, and picking the same as Windows goes back to following it. (From release 1.1.2.)
- **Remembered:** your place, units and light/dark choice are kept between runs.
- **Links:** the **Open-Meteo.com** credit opens in your normal browser.
- **Pin it:** right-click its taskbar icon → **Pin to taskbar**.

"My location" always works here. The VRChat Allow Untrusted URLs setting only applies inside VRChat.

---

## "Windows protected your PC"

SmartScreen shows this for apps that aren't signed with a paid code-signing certificate from a certificate authority. EDX Live Weather is free, so it isn't. Click **More info → Run anyway**.

**Want to check it's genuine first?** Download `SHA256SUMS` from the same release and compare:
```powershell
Get-FileHash .\EDX-Live-Weather_1.0.1_x64-setup.exe
```
The hash must match the line for that file in `SHA256SUMS`.

**Prefer a signed copy?** Sign it on your own PC as EDX_X11 or yourself ([how](Building-the-Windows-App#sign-your-build)), or [build it yourself](Building-the-Windows-App).

---

## "E_DX stole your cookie"

If the app can't start because something it needs is missing, or it crashes, you get a box titled **"EDX Live Weather: something went missing"**:

> E_DX stole your cookie, and E_DX broke something. Run!

Under that it says **what** broke and how to fix it:
1. **Usually:** the WebView2 Runtime is missing or broken. Install it from Microsoft (search "WebView2 Runtime" and choose the **Evergreen Bootstrapper**), then open the app again.
2. **Otherwise:** reinstall with the setup `.exe` or `.msi`. They install WebView2 too.
3. **Still broken?** [Open an issue](https://github.com/Edx-X11/E_DX-s-weather-script/issues) with the text from the box.

The app shows this box instead of just disappearing, so you always know what went wrong.

---

## Where it keeps things

| What | Where |
|---|---|
| The app (setup `.exe`) | `%LOCALAPPDATA%\EDX Live Weather\` |
| The app (`.msi`) | `C:\Program Files\EDX Live Weather\` |
| Your place and units, WebView2 data | `%LOCALAPPDATA%\com.edx-x11.liveweather\` |

---

## Uninstall

- **Setup `.exe` or `.msi`:** **Settings → Apps → Installed apps → EDX Live Weather → Uninstall**.
- **MSI, silently:** `msiexec /x EDX-Live-Weather_1.0.1_x64.msi /qn`
- **Portable:** delete the file.
- **Everything, including your settings:** also delete `%LOCALAPPDATA%\com.edx-x11.liveweather\`.

---

## Security

- **The page's own lock still applies.** The board page keeps its Content-Security-Policy, which allows only its own script (pinned by SHA-256) and the three weather hosts.
- **No access to your PC.** The page gets no Tauri commands: no files, no shell, no system access.
- **Navigation is locked.** The window can only ever show the board. Any other address is blocked, and new windows are blocked.
- **Links only open over https,** and they open in your normal browser.
- **No tracking.** No analytics, no crash reports, no telemetry.
- **Tested on every build.** GitHub tests each build on a real Windows machine: it launches the app, forces the error box, and installs, runs and uninstalls both installers. Releases only ship builds that passed.

More: [Security and Privacy](Security-and-Privacy).

---

## Windows App or Edge-Window App?

| | Windows App | [Edge-Window App](Windows-Edge-Window-App) |
|---|---|---|
| Install | normal Windows installer | unzip + run `Create Shortcut.cmd` |
| Uninstall | Settings → Apps | delete shortcuts and folder |
| Signed | no paid certificate | self-signed as EDX_X11 on your PC |
| Shows | the same board | the same board |
| Pick it if | you want a normal app | you want it signed on your own PC with no installer |

Both can be on the same PC at once.
