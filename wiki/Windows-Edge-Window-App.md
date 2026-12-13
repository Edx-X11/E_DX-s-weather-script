# Windows Edge-Window App

The original Windows version: the board page opened in **Microsoft Edge's app mode** (its own window with no tabs or address bar), plus scripts that sign it as **EDX_X11** on your PC.

Looking for a normal installer? See the [Windows App](Windows-App) instead. Both show the same board, including the light version (**Rose Dawn**) from release 1.1.2: it follows Windows' light or dark setting, and the sun/moon button next to °C switches it.

---

## Requirements

- **Windows 10 or 11.**
- **Microsoft Edge,** which comes with Windows.
- **No admin rights,** nothing to install.

## Install

1. Download **`EDX-Weather-Windows.zip`** from the [latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest).
2. Unzip it somewhere permanent, for example `Documents\EDX Weather`. The shortcut points at this folder, so don't leave it in Downloads.
3. **Sign it (recommended, once):** double-click **`Sign App.cmd`**. Windows asks whether to trust **EDX_X11**: choose **Yes**. ([What signing does](#what-signing-does))
4. **Make the shortcut:** double-click **`Create Shortcut.cmd`**. This puts **E_DX Weather** on your Desktop and in the Start menu.
5. Open it. To pin it: right-click its taskbar icon → **Pin to taskbar**.

## What's in the zip

| File | What it does |
|---|---|
| `index.html` | The board page itself |
| `Create Shortcut.cmd` | Double-click launcher for `Create-Shortcut.ps1` |
| `Create-Shortcut.ps1` | Checks everything, then makes the shortcuts |
| `Sign App.cmd` | Double-click launcher for `Sign-WindowsApp.ps1` |
| `Sign-WindowsApp.ps1` | Creates the EDX_X11 certificate and signs the script |
| `edx-weather.ico` | The icon |
| `README.md` | The short guide |

## What signing does

`Sign App.cmd`:
1. **Creates a code-signing certificate** named **EDX_X11**, stored in your Windows user account. Its private key is marked non-exportable, so it can't be copied off your PC.
2. **Trusts it** on your PC (Trusted Root and Trusted Publishers for your user only), and saves the public part as `EDX_X11.cer`.
3. **Signs `Create-Shortcut.ps1`,** with a timestamp from DigiCert, so the signature stays valid after the certificate expires.

After that, **`Create Shortcut.cmd` runs the script under PowerShell's `AllSigned` policy.** If anyone changes even one character, Windows refuses to run it.

**Unsigned?** `Create Shortcut.cmd` still works, but asks you to confirm (Y/N) first.

**Sharing it?** The certificate is self-made, so other PCs show "unknown publisher" unless they import `EDX_X11.cer`. Removing that for everyone needs a paid certificate.

## The safety checks

Before it makes the shortcut, `Create-Shortcut.ps1` checks:
- **The page's fingerprint:** `index.html`'s SHA-256 must match the one built into the script. A changed or swapped page is refused.
- **Edge is genuine:** `msedge.exe` must be signed by Microsoft.

The shortcut then opens Edge:
- in **app mode**
- with **its own profile** in `%LOCALAPPDATA%\EDX_X11\EDX Weather\EdgeProfile`, so it can't see your normal browsing
- with **extensions off**
- at **900 × 660**

The page itself:
- **Content-Security-Policy:** runs only its own script (pinned by SHA-256) and can only contact the three weather hosts
- **Request limits:** 15-second timeout, 256 KB size cap, no redirects
- **Checks all incoming text and numbers** before showing them

## Uninstall

1. Delete the Desktop and Start menu shortcuts.
2. Delete the folder you unzipped to.
3. Delete `%LOCALAPPDATA%\EDX_X11\EDX Weather`.
4. *(Optional)* Remove the certificate: run `certmgr.msc`, then delete **EDX_X11** from **Personal**, **Trusted Root Certification Authorities** and **Trusted Publishers**.

## Problems

| Message | Fix |
|---|---|
| "isn't signed yet, or was changed" | Run `Sign App.cmd` again. Updating the files breaks the old signature. |
| "index.html doesn't match this release" | A file was changed or comes from another version. Download the zip again. |
| "Microsoft Edge wasn't found" or "isn't signed by Microsoft" | Repair or update Edge from Settings → Apps. |
| Blank window | Press F5. Check your internet. |
