# Browser Extension

The weather board in your browser's toolbar, for **Chrome, Edge, Brave, Opera and Firefox**. Click the button for the full board; the button itself shows the temperature of the place you picked.

It's the same board as every other version: the same six places, **My location**, **Refresh** and **°C/°F**, and the same checks on every value it shows. It arrived in Weather Board 1.1.0.

---

## What it does

- **The full board in a popup.** Click the toolbar button to open it.
- **The temperature on the button.** It shows the place you last picked (at first, **My location**, or the place in your time zone if that isn't available), refreshes every 30 minutes, and its colour follows the weather, like the board's accent bar. Hover over the button for the place and conditions. You can switch it off (see [Settings](#settings)).
- **Light or dark.** It follows your computer's light or dark setting, with a sun/moon button next to °C to switch. Your choice is remembered; picking the same as your computer goes back to following it. (From Weather Board 1.1.2.)
- **Remembers your choices** (place, °C or °F, the badge) in this browser only.

---

## Install

Download the extension from the **[latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest)**.

### Chrome, Edge, Brave and Opera

1. Download `edx-live-weather-<version>-chrome.zip` and unzip it somewhere it can stay. The browser loads it from that folder, so don't delete it.
2. Open the extensions page:
   - Chrome: `chrome://extensions`
   - Edge: `edge://extensions`
   - Brave: `brave://extensions`
   - Opera: `opera://extensions`
3. Turn on **Developer mode**.
4. Click **Load unpacked** and choose the unzipped folder.
5. Open the puzzle-piece menu and pin **EDX Live Weather** so it stays on the toolbar.

To update, download the new zip, replace the folder's contents, and click the reload arrow on the extension's card.

### Firefox (140 or newer)

- **Signed version (when the release has one):** open `edx-live-weather-<version>-firefox.xpi` in Firefox (drag it onto a Firefox window) and click **Add**. It stays installed. Releases from 1.1.1 include it.
- **Unsigned version, for trying it out:** open `about:debugging#/runtime/this-firefox`, click **Load Temporary Add-on…** and choose `edx-live-weather-<version>-firefox.zip`. Firefox removes it when it closes.

---

## My location

- **Chrome, Edge, Brave and Opera:** **My location** works straight away, as in the other apps.
- **Firefox:** My location is an **optional permission**. The first time you click it, Firefox asks whether to let the extension send your request to the location server. Say no and everything else still works; you can change your mind in the extension's settings.

Either way, it asks the [My Location Worker](My-Location-Worker), which works out your rough area from your IP address and stores nothing. With a VPN on, you get the VPN's location.

---

## Settings

Right-click the toolbar button → **Options** (Firefox: **Manage Extension → Preferences**).

| Setting | What it does |
|---|---|
| **Show the temperature on the toolbar button** | Turns the badge on or off. |
| **Allow My location** (Firefox) | Gives or takes away the optional location permission. |

The settings page also lists exactly what the extension sends, and follows the same light or dark setting.

---

## What it can reach

- **Permissions:** only **storage** (your choices) and **alarms** (the 30-minute refresh). It asks for **no access to the websites you visit**.
- **Connections:** its Content-Security-Policy lets it talk to only three places, the same ones the board already uses:
  - GitHub Pages (`edx-x11.github.io`) for the weather list
  - the My Location Worker (`*.workers.dev`), only when you press **My location**
  - Open-Meteo (`api.open-meteo.com`) as a fallback
- **No account, no tracking, no analytics, no cookies.**
- **Firefox data declaration:** the extension tells Firefox it collects nothing by default, and **location** only if you turn on My location.

More detail: [Security and Privacy](Security-and-Privacy).

---

## How it's tested

GitHub builds the extension on every change, loads it into a real Chromium browser against the live weather services, and runs Mozilla's add-on checks on the Firefox version. The popup is built from the same page as the [Windows App](Windows-App), so there's still only one board to maintain.

---

## Problems

| Problem | Fix |
|---|---|
| **The button shows no temperature** | Check **Show the temperature on the toolbar button** is on in Options. Hover over the button: if it says it can't reach the weather services, check your internet connection or a firewall blocking `edx-x11.github.io`. It refreshes every 30 minutes, or straight away when you open the popup and pick a place. |
| **"Load unpacked" isn't there** | Turn on **Developer mode** on the extensions page first. |
| **Chrome: the extension disappeared after moving the folder** | It loads from the folder you chose. Load it again from its new place. |
| **Firefox: it's gone after restarting** | You loaded the unsigned `.zip` as a temporary add-on. Use the signed `.xpi` from the release. |
| **Firefox: My location does nothing** | You turned down the permission. Allow it in the extension's Options. |
| **My location shows the wrong place** | It's based on your IP address; a VPN or mobile network can place you elsewhere. |
