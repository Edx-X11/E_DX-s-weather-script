# E_DX Weather for the Linux terminal

The VRChat weather board in your terminal, by EDX_X11. It has the same layout, colours, places and data as the Unity board and the Windows app.

```
▌ E_DX WEATHER                          Updated 10 Dec 08:37 UTC  ·  Open-Meteo
▌ Glasgow, GB
▌ ████   ██████ ████    Overcast
▌   ██   ██  ██ █  █    H 11°   L 3°
▌ ██████ ██████         Local time 08:57
▌ Feels 7°   Humidity 84%   Wind 16 km/h
▌ ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀  ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀  ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀
▌  Fri                Sat                Sun
▌  4° / 0°            7° / 1°            9° / 6°
▌  1 Glasgow   2 London   3 New York   4 Tokyo   5 Sydney   6 Los Angeles
```

It needs only `python3`, with no extra packages.

## Install

```bash
./install.sh                 # for you: ~/.local/bin/edx-weather
sudo ./install.sh --system   # for everyone: /usr/local/bin/edx-weather
./install.sh --uninstall
```

## Use

| Command | What it does |
|---|---|
| `edx-weather` | Live board. Keys: **1-6** pick a place, **m** My location, **r** Refresh, **u** °C/°F, **q** Quit |
| `edx-weather --once` | Prints the board once and exits. Add it to `~/.bashrc` to see the weather in every new terminal |
| `edx-weather Tokyo` / `edx-weather 4` | Shows that place |
| `edx-weather me -f` | Shows your location in °F |
| `NO_COLOR=1 edx-weather --once` | Prints without colours |

Your last place and units are saved in `~/.config/edx-weather/settings.json`.

## Security

- **HTTPS only:** the app talks only to the three weather hosts, and never follows a redirect elsewhere.
- **Limits on replies:** each reply has a 15-second timeout and a 256 KB size cap.
- **Text is cleaned:** everything shown is first stripped of escape codes and other control characters. A bad reply can't take over your terminal (change its title, copy to your clipboard, clear the screen) or flip text direction.
- **Numbers are checked:** they have to be real and within sane ranges before they're shown.
