# E_DX Weather Board (VRChat)

A live weather board for VRChat worlds. It's the VRChat add-on for E_DX's weather script.

**Make one:** Tools > E_DX > Weather Board > Create Weather Board, or right-click in the Hierarchy and choose E_DX > Weather Board.

**Needs:** a VRChat world project (SDK 3.10 or newer, with UdonSharp). It uses no other packages.

- Data comes from https://edx-x11.github.io/E_DX-s-weather-script/weather.json. GitHub Actions updates it every 30 minutes.
- github.io is on VRChat's trusted list, so players don't need "Allow Untrusted URLs".
- The board is local to each player, so nothing is synced.
- **Near me** opens the place whose time zone matches the player's clock. It never uses their location or IP address.
- Change the places in `vrchat/cities.txt` in the GitHub repo. The first 6 get buttons.
