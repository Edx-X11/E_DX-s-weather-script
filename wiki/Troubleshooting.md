# Troubleshooting

Find your problem by where it happens. If it isn't here, [open an issue](https://github.com/Edx-X11/E_DX-s-weather-script/issues).

**Jump to:** [VCC](#vcc) · [Unity](#unity) · [In VRChat](#in-vrchat) · [Windows app](#windows-app) · [Edge-window app](#edge-window-app) · [Linux](#linux-terminal) · [Data and GitHub](#data-and-github)

---

## VCC

| Problem | Fix |
|---|---|
| **"EDX Live Weather Board" isn't in the package list** | Add the listing first: [VRChat World Setup → Way 1](VRChat-World-Setup#1-add-the-e_dx-listing-once-per-pc). Check that **E_DX Packages** is ticked under Settings → Packages. |
| **"Add to VCC" does nothing** | VCC (or ALCOM) must be installed and allowed to handle `vcc://` links. Add the listing by hand instead: Settings → Packages → Add Repository → `https://edx-x11.github.io/E_DX-s-weather-script/vpm.json` |
| **Adding the listing fails / 404** | The data workflow hasn't published yet, or GitHub Pages is off (only on forks). Open the URL in a browser: it should show JSON. |
| **"Hash mismatch" when installing** | The listing was mid-update. Wait 2 minutes and refresh VCC. |
| **The package needs a newer SDK** | Update **VRChat SDK - Worlds** to 3.10.4 or newer in Manage Project. |
| **It's an avatar project** | The board is for worlds only. Make a World project. |

## Unity

| Problem | Fix |
|---|---|
| **No EDX Assets menu** | Wait for Unity to finish compiling (bottom-right spinner). Check the Console for red errors from *other* scripts: one broken script stops all scripts compiling. VCC users can try **Reinstall Board Scripts**, or reimport. |
| **The .unitypackage import made no folder** | You may have imported an old copy. Use the [drag-in folder](VRChat-World-Setup#way-3-drag-the-folder-in-always-works). |
| **"The Udon program asset was just created and UdonSharp is still picking it up"** | Wait a few seconds and use the menu again. If it keeps happening: select `EDXWeatherBoard.asset` → **Compile All UdonSharp Programs** in the Inspector. |
| **"The associated script cannot be loaded"** | Same cause: UdonSharp hasn't compiled the program yet. Same fix. |
| **`[EDX Assets]` warning after 90 seconds** | UdonSharp didn't finish. Use the manual fix above, then **Rebuild Weather Board Prefab**. |
| **No `EDX Weather Board.prefab`** | **EDX Assets → Weather Board → Rebuild Weather Board Prefab** |
| **An update replaced my changes to the prefab** | Layout changes rebuild the prefab. Make your tweaks on the board **in your scene** (overrides); those are kept. |
| **The temperature looks tiny or the board is see-through** | You have an old layout. Rebuild the prefab (layout 2 fixed both). |
| **Errors mentioning `IUdonEventReceiver`** | Your Worlds SDK is older than 3.10.4. Update it. |
| **Someone upgraded the project to Unity 6** | VRChat worlds must be built with 2022.3.22f1. Restore a backup or make a new project with VCC. |

## In VRChat

| Board says / does | Why and fix |
|---|---|
| **"Loading weather..." forever** | The world can't reach GitHub. Check your connection. In the editor, check the Console. |
| **"Couldn't load weather (…). Retrying in a minute."** | A network hiccup, or GitHub was briefly down. It retries by itself. |
| **"…the weather list isn't published yet"** | Only on forks or a new copy: GitHub Pages isn't on or hasn't run yet. See [Running Your Own Copy](Running-Your-Own-Copy#2-publish-your-weather-data). |
| **"Couldn't refresh… Showing the last data."** | Temporary. The board keeps the last good data. |
| **Shows my time zone's place, not my town** | **Allow Untrusted URLs** is off: Settings → Comfort & Safety → turn it on → press **My location**. |
| **"My location" is the wrong town** | It's from your IP address. VPNs and mobile networks move you. |
| **"Still finding your location"** | Wait a few seconds. |
| **"Just refreshed, try again in a few seconds."** | Refresh has a short cool-down. |
| **Buttons don't react** | The board must stay on the **Default** layer and keep its **VRC Ui Shape**. Moving it to the UI layer breaks clicking. Recreate it from the menu. |
| **Buttons react for me but other players see nothing change** | That's on purpose: every player picks their own place. |
| **The time on the board is wrong** | It's the shown *place's* local time, worked out from your device's UTC clock. If it's off by hours, your PC's clock or time zone is set wrong. |
| **"Updated" time is old** | See [Data and GitHub](#data-and-github). |

## Windows app

| Problem | Fix |
|---|---|
| **"Windows protected your PC"** | **More info → Run anyway.** The app isn't signed with a paid certificate. To be sure, check it against `SHA256SUMS`: `Get-FileHash <file>`. |
| **"E_DX stole your cookie, and E_DX broke something. Run!"** | Something the app needs is missing; the box says what. It's usually the **WebView2 Runtime**: install it from Microsoft (search "WebView2 Runtime", choose the Evergreen Bootstrapper), or reinstall with the setup `.exe` or `.msi`, which install it. |
| **The portable .exe shows the cookie box** | The portable version can't install WebView2. Install it as above, or use the setup `.exe`. |
| **The MSI asks for admin** | MSIs install for everyone. Use the setup `.exe` to install for just you, without admin. |
| **The window is blank or says it couldn't load** | Check your internet. Press **Refresh**. A firewall or proxy might be blocking `edx-x11.github.io`. |
| **The window is tiny or huge** | Resize it: the board scales. The smallest size is 450 × 330. |
| **The Open-Meteo link didn't open** | It opens in your default browser. Check that one is set in Settings → Apps → Default apps. |
| **Reset everything** | Uninstall, then delete `%LOCALAPPDATA%\com.edx-x11.liveweather`. |

## Browser extension

| Problem | Fix |
|---|---|
| **"Load unpacked" isn't there** | Turn on **Developer mode** on the extensions page first. |
| **The button shows no temperature** | Check **Show the temperature on the toolbar button** in the extension's Options. Hover over the button: if it can't reach the weather services, check your connection or a firewall blocking `edx-x11.github.io`. |
| **Chrome: the extension disappeared** | It loads from the folder you unzipped. If you moved or deleted it, load it again. |
| **Firefox: it's gone after restarting** | You loaded the unsigned `.zip` as a temporary add-on. Use the signed `.xpi` from the release. |
| **Firefox: My location does nothing** | You turned the permission down. Allow it in the extension's Options (**Manage Extension → Preferences**). |

More: [Browser Extension](Browser-Extension).

## Edge-window app

| Problem | Fix |
|---|---|
| **"isn't signed yet, or was changed"** | Run `Sign App.cmd` again. Updating the app breaks the old signature. |
| **"index.html doesn't match this release"** | A file was changed or is from another version. Download the zip again. |
| **"Microsoft Edge wasn't found" / "not signed by Microsoft"** | Repair or update Edge: Settings → Apps → Microsoft Edge → Modify → Repair. |
| **The shortcut broke after moving the folder** | Run `Create Shortcut.cmd` again from the new place. |

## Linux terminal

| Problem | Fix |
|---|---|
| **`edx-weather: command not found`** | Add `~/.local/bin` to your PATH. The installer prints the line to add. Then open a new terminal. |
| **Colours look wrong or garbled** | Your terminal may not support 24-bit colour. The app falls back to 256 colours; if it still looks off, use `--no-color`. |
| **The board is cut off** | Make the terminal bigger, or use `--once`. |
| **`python3: not found`** | Install Python 3.8+. Arch: `sudo pacman -S python`. |
| **Hangs, then "couldn't load"** | Check your internet, or a proxy. It gives up after a short time limit. |

## Data and GitHub

| Problem | Fix |
|---|---|
| **"Updated" time stopped moving** | GitHub pauses scheduled workflows after 60 days of no activity in a repo. Run **VRChat weather board data** by hand, or push any change. |
| **The data workflow fails at "deploy"** | GitHub Pages isn't on: **Settings → Pages → Source: GitHub Actions**, then run it again. |
| **A place is missing** | The geocoder couldn't find it. The log says `skipped`. Add the country code in `cities.txt`. |
| **The release workflow says the release exists** | Versions can't be reused. Pick the next number. |
| **The build fails at "check the Windows security fingerprints"** | `desktop-app/index.html` changed without updating the fingerprints. Run `python3 vrchat/build.py windows` and commit. |
| **The Windows test step fails** | Open the run → the **Windows-App-Test-Screenshots** artifact shows what the app showed. The log lists each PASS and FAIL. |
