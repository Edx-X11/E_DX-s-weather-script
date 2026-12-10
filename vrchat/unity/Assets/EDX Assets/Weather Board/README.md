# E_DX Weather Board (VRChat)

A live weather board for VRChat worlds. It's the VRChat add-on for E_DX's weather script.

**Add one:** drag **`EDX Weather Board.prefab`** (in this folder) into your scene. You can also use EDX Assets > Weather Board > Create Weather Board, or right-click in the Hierarchy and choose EDX Assets > Weather Board.

The prefab is made automatically the first time the project opens with this folder in it. If it's missing, use EDX Assets > Weather Board > Rebuild Weather Board Prefab.

**Needs:** Unity 2022.3.22f1 and VRChat Worlds SDK 3.10.4 or newer (UdonSharp comes with it). It uses no other packages.

Open source under GPL-3.0, by EDX_X11. Weather data by Open-Meteo.com (CC BY 4.0).

- Data comes from https://edx-x11.github.io/E_DX-s-weather-script/weather.json. GitHub Actions updates it every 30 minutes.
- github.io is on VRChat's trusted list, so players don't need "Allow Untrusted URLs".
- The board is local to each player, so nothing is synced.
- **My location**: if you set **Location Url** to your Cloudflare Worker (see `vrchat/location-worker` in the GitHub repo), players with Allow Untrusted URLs on see their own area, worked out from their IP address. Everyone else sees the place in their time zone, plus a prompt explaining how to turn the setting on.
- Change the places in `vrchat/cities.txt` in the GitHub repo. The first 6 get buttons.
