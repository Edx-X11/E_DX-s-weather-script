# E_DX Weather for your desktop

The VRChat weather board as a Windows desktop app. It has the same layout, colours and buttons, and gets its weather from the same places:
- **My location** comes from your Cloudflare Worker.
- **The 6 places** come from `weather.json` on GitHub Pages. Until that's published, the app asks Open-Meteo for them directly.

## Install

1. Keep these files together in one folder: `index.html`, `edx-weather.ico`, `Create-Shortcut.ps1`, `Create Shortcut.cmd`.
2. Double-click **`Create Shortcut.cmd`**.
3. Open **E_DX Weather** from your Desktop or the Start menu.
4. To pin it, right-click its taskbar icon and choose **Pin to taskbar**.

The app opens in Microsoft Edge's app mode: its own window with no tabs or address bar.

## Is it safe?

Yes. It runs inside Edge's normal browser sandbox, so it can't read your files or run programs. It only fetches weather data. It remembers your chosen place and °C/°F in Edge's local storage, on this PC only.

**My location** sends your IP address to your own Cloudflare Worker, which stores nothing. With a VPN on, the app shows the VPN's location.

## If you move the folder

Run `Create Shortcut.cmd` again, because the shortcuts point to the old folder. To remove the app, delete the shortcuts and this folder.
