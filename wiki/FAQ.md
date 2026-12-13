# FAQ

### Is it free?
Yes, completely, and it stays that way: no paid tiers, no ads, no tracking. It's open source under the GPL-3.0.

### Can I use the board in my world?
Yes. Install it ([VRChat World Setup](VRChat-World-Setup)) and upload. Public, friends or private worlds are all fine. No credit is required in the world beyond the Open-Meteo credit the board already shows, but a shout-out to EDX_X11 is always appreciated.

### Does it work on Quest?
Probably, but it **hasn't been tested yet**. The board uses only standard Unity UI and VRChat's string loading, which both work on Quest. If you try it, please report back.

### Why do players need "Allow Untrusted URLs" for My location?
VRChat only lets worlds load text from trusted sites. The weather list is on GitHub Pages (trusted), so the buttons always work. The "My location" helper runs on Cloudflare `workers.dev`, which isn't on the list. Without the setting, the board shows the place in the player's time zone instead. See [For VRChat Players](For-VRChat-Players).

### Can E_DX see where I am?
**No.** The My location Worker stores nothing and keeps no logs, and the developer's dashboard only shows totals like request counts. Cloudflare itself sees your IP address, as for any site it serves, and Open-Meteo never does. Full details: [My Location Worker → Privacy](My-Location-Worker#privacy-no-data-is-stored-and-e_dx-cant-see-who-you-are).

### How often does the weather update?
The data is fetched every **30 minutes** (at :07 and :37). Boards reload every **15 minutes**, and **Refresh** reloads straight away.

### How accurate is it?
It's as good as Open-Meteo, which combines national weather services' forecasts. It's for the place's centre, so hills, coasts and big cities can differ locally.

### Can I change the places?
On your own copy, yes: edit `vrchat/cities.txt` ([how](Places-and-Time-Zones#changing-the-places)). The buttons follow the data, so you don't need to re-upload your world.

### Can I change the colours?
Yes. Each board has colour settings in the Inspector ([Board Settings](Board-Settings#colours-blood-moon)).

### Why not just call a weather API from the world?
VRChat worlds can't build web addresses at runtime, can't keep API keys secret, and can only reach trusted sites. GitHub fetching the weather on a schedule gets around all three. See [How It Works](How-It-Works).

### Why does Windows warn about the app?
It isn't signed with a paid code-signing certificate, which costs hundreds a year. Click **More info → Run anyway**, or check it against `SHA256SUMS`. See [Windows App](Windows-App#windows-protected-your-pc).

### Which Windows version should I use?
The **[Windows App](Windows-App)** (setup `.exe`) for most people. The **[Edge-window app](Windows-Edge-Window-App)** if you want it signed as EDX_X11 on your own PC without an installer.

### What does "E_DX stole your cookie, and E_DX broke something. Run!" mean?
That the Windows app couldn't start because something was missing, usually the WebView2 Runtime. The box tells you what and how to fix it. See [Troubleshooting](Troubleshooting#windows-app).

### Can I sell it or use it commercially?
The code is GPL-3.0, which allows selling, but the weather comes from **Open-Meteo's free service, which is for non-commercial use only**. A commercial copy would need Open-Meteo's paid plan. EDX Live Weather itself is and stays free.

### Can I make my own version?
Yes, that's what the GPL is for. Fork it, change it, share it, and keep it open source under the same licence with the credits. See [Running Your Own Copy](Running-Your-Own-Copy).

### Does it need VRCFury or other packages?
No. Only the VRChat Worlds SDK (3.10.4+).

### Is there a light mode?
Yes, from release 1.1.2. The Windows apps and the browser extension have **Rose Dawn**, a light version of the board. They follow your computer's light or dark setting, and the sun/moon button next to °C switches it. The VRChat board stays dark, and the Linux terminal board uses your terminal's colours.

### Does the browser extension read the websites I visit?
No. It asks for no website access at all, only storage (your choices) and a 30-minute timer, and it can only connect to the three weather services the board uses. See [Browser Extension](Browser-Extension).

### Is there a macOS version?
The [browser extension](Browser-Extension) works in Chrome, Edge, Brave, Opera and Firefox on macOS, and the Linux terminal app runs on macOS as-is. There's no separate macOS window app yet. The Windows app is built with Tauri, which supports macOS, so it's possible in future.

### Who made it?
**EDX_X11** (E_DX), from Glasgow, which is why Glasgow is the first button. Find E_DX on GitHub as [Edx-X11](https://github.com/Edx-X11), at [etworks.xyz](https://etworks.xyz/), by email at matt@etworks.xyz, or on Discord as **spano._**.
