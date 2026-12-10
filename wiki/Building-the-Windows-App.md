# Building the Windows App

How to compile your own `.exe` and installers from the source, change the app, give your build its own identity, sign it, and test it.

The app lives in **`vrchat/windows-app/`** in the repo. It's free and open source (GPL-3.0): you can build, change and share it, as long as your changed versions stay open source too.

---

## Two ways to build

| | On your PC | On GitHub |
|---|---|---|
| You need | Windows + build tools (below) | a GitHub account |
| Time | ~5 min first time, ~1 min after | ~10 min per run |
| Good for | changing things and trying them fast | getting builds without installing anything |

---

## Build on GitHub (nothing to install)

1. **Fork** [the repo](https://github.com/Edx-X11/E_DX-s-weather-script).
2. In your fork, open **Actions**, and click **I understand my workflows, go ahead and enable them** if asked.
3. Open **Build weather apps → Run workflow → Run workflow**. Pushing a change under `vrchat/` also starts it.
4. When it's green, open the run. Under **Artifacts** you'll find:
   - **EDX-Live-Weather-Windows-App:** the portable `.exe`, `.msi` and setup `.exe`
   - **Windows-App-Test-Screenshots:** screenshots from the automatic tests

---

## Build on your PC

### What you need (once)

| Tool | Get it | Why |
|---|---|---|
| **Windows 10 / 11** | | Windows installers are built on Windows |
| **Microsoft C++ Build Tools** | [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/): in the installer, tick **Desktop development with C++** | Rust uses Microsoft's linker |
| **Rust** | [rustup.rs](https://rustup.rs/): run `rustup-init.exe`, accept the defaults | Compiles the app |
| **Node.js 18+** | [nodejs.org](https://nodejs.org/), the LTS version | Runs the Tauri build tool |
| **WebView2 Runtime** | Already on most PCs | Shows the board |
| **Git** *(optional)* | [git-scm.com](https://git-scm.com/) | To clone. Or use **Code → Download ZIP** on GitHub. |

Tauri's [Windows prerequisites guide](https://v2.tauri.app/start/prerequisites/) has screenshots of each install.

**Check they're all there** (in a new terminal):
```powershell
rustc --version
cargo --version
node --version
npm --version
```

### Build

```powershell
git clone https://github.com/Edx-X11/E_DX-s-weather-script.git
cd E_DX-s-weather-script\vrchat\windows-app
npm install
npm run build
```

- **`npm install`** downloads the Tauri build tool into `node_modules\` (once).
- **`npm run build`** copies the board page in (`copy-page.mjs`), compiles the app, then makes both installers.

**Use the whole repo.** The app is built from `vrchat/desktop-app/index.html`, so building from the `windows-app` folder on its own stops with the "E_DX stole your cookie" message and the path of the missing file.

### What you get

| File | Where |
|---|---|
| The app | `src-tauri\target\release\edx-live-weather.exe` |
| MSI | `src-tauri\target\release\bundle\msi\EDX Live Weather_<version>_x64_en-US.msi` |
| Setup `.exe` | `src-tauri\target\release\bundle\nsis\EDX Live Weather_<version>_x64-setup.exe` |

GitHub renames them to `EDX-Live-Weather_<version>_x64…` for releases.

### Try changes quickly

```powershell
npm run dev
```
Opens the app straight away without making installers. Close it, change things, run it again.

---

## Test your build

```powershell
# put the three files into out\ with the release names, then:
pwsh -File .\test-app.ps1 -SkipInstallers     # safe on your own PC
pwsh -File .\test-app.ps1                     # also installs + uninstalls both installers
```

The script checks:
1. **The files:** all three exist and have sane sizes.
2. **The page:** the app's page is identical to the Edge app's.
3. **Launch:** the portable `.exe` opens its window and keeps running while the weather loads.
4. **The error box:** with WebView2 deliberately pointed at nothing, the app shows the **"something went missing"** box instead of vanishing.
5. **The MSI** *(skipped with `-SkipInstallers`)*:
   - installs silently
   - appears in Settings → Apps with the right version and the publisher EDX_X11
   - creates its Start menu shortcut
   - runs
   - uninstalls cleanly
6. **The setup `.exe`** *(also skipped with `-SkipInstallers`)*:
   - installs for the current user only, with no admin needed
   - runs
   - uninstalls cleanly

It saves screenshots to `test-screenshots\` and ends with **"All good. No buggies."**, or a list of what failed.

The Rust unit tests check that the navigation lock blocks look-alike addresses, and check the error text:
```powershell
cd src-tauri
cargo test
```

GitHub runs both on every build, and the release workflow only publishes builds that passed.

---

## Make it your own

| To change | Edit | Then |
|---|---|---|
| **The board** (layout, colours, text) | `vrchat/desktop-app/index.html` | Run `python3 vrchat/build.py windows` from the repo root (updates the page's security fingerprints), then rebuild |
| **Data sources** | `WORKER` / `PAGES` in `index.html` **and** the hosts in its `Content-Security-Policy` | The page can only contact hosts in its CSP. See [Running Your Own Copy](Running-Your-Own-Copy). |
| **Window title / size** | `src-tauri/src/main.rs`: `.title(…)`, `.inner_size(…)`, `.min_inner_size(…)` | |
| **App name** | `productName` in `src-tauri/tauri.conf.json` | |
| **Icon** | the files in `src-tauri/icons/` | or `npx tauri icon my-icon.png` from one 1024×1024 PNG |
| **Version** | `version` in `tauri.conf.json` **and** `Cargo.toml` | numbers only (`1.2.0`): MSI rejects anything else |
| **Install for everyone vs per user** | `bundle.windows.nsis.installMode`: `currentUser`, `perMachine` or `both` | |

### Sharing your own build? Give it its own identity

Otherwise Windows treats it as EDX Live Weather and it can replace or clash with the real one. In `src-tauri/tauri.conf.json`, change:

| Key | Example | Why |
|---|---|---|
| `identifier` | `com.yourname.weather` | where settings are stored; must be unique |
| `bundle.windows.wix.upgradeCode` | a new GUID: `[guid]::NewGuid()` in PowerShell | the MSI's identity; **never** reuse E_DX's |
| `productName` | `Your Weather` | the name in Settings → Apps |
| `bundle.publisher` | your name | |

Also keep the GPL notice and the Open-Meteo credit. Both are required.

---

## Sign your build

Signing means Windows notices if anyone changes your file.
- **A self-made certificate** removes SmartScreen warnings only on PCs that trust it.
- **For everyone,** you need a certificate from a certificate authority, such as an OV or EV certificate or Azure Trusted Signing.

**With the EDX_X11 certificate** (made by `Sign App.cmd` in the [Edge-window app](Windows-Edge-Window-App)), or your own:

```powershell
$cert = Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert |
        Where-Object Subject -eq "CN=EDX_X11" | Select-Object -First 1
Set-AuthenticodeSignature -FilePath .\src-tauri\target\release\edx-live-weather.exe `
    -Certificate $cert -TimestampServer "http://timestamp.digicert.com"
```

**To have the installed copy signed too:**
1. Build: `npm run build`
2. Sign `edx-live-weather.exe` (above)
3. Remake the installers from the signed exe: `npx tauri bundle`
4. Sign the `.msi` and setup `.exe` with the same command

**With a real certificate:** put its thumbprint in `bundle.windows.certificateThumbprint` in `tauri.conf.json`. Tauri then signs everything during the build.

---

## How it's put together

| File | What it does |
|---|---|
| `package.json` | `npm run build` / `dev` / `page`, and the Tauri CLI version |
| `copy-page.mjs` | Copies `../desktop-app/index.html` into `dist/`, or stops with the cookie message if it's missing |
| `src-tauri/tauri.conf.json` | Name, version, identifier, icons, installers |
| `src-tauri/Cargo.toml` | Rust dependencies (Tauri 2, the opener plugin, `windows-sys` for the error box) and a small optimised release build |
| `src-tauri/src/main.rs` | The window, the navigation lock, links in the browser, the error box, and the unit tests |
| `test-app.ps1` | The real-machine test script |

**Why Tauri?** It uses the WebView2 already in Windows, so the app is about 3 MB instead of over 100 MB for an Electron app. The board page runs unchanged, and Tauri makes `.msi` and setup `.exe` installers itself.
