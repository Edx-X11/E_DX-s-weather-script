# Linux Terminal App

The board, drawn in your terminal: the same places, data and Blood Moon colours as the VRChat board. One Python file with no extra packages.

```
edx-weather            # live board, keys to switch places
edx-weather --once     # print once and exit, great for your shell start-up
```

---

## Requirements

| What | Notes |
|---|---|
| **Python 3.8+** | Nothing else: it uses only Python's standard library. Arch: `sudo pacman -S python`. Debian/Ubuntu: `sudo apt install python3`. |
| **A terminal** | Any. **Full 24-bit colour** in terminals that support it: Konsole, kitty, Alacritty, GNOME Terminal, WezTerm, foot, Windows Terminal. A **256-colour** version everywhere else. |
| **Internet** | For the weather. |

It also runs on **macOS**, and on **Windows** inside WSL.

---

## Install

1. Download **`edx-weather-linux.tar.gz`** from the [latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest).
2. Unpack it and run the installer:
   ```bash
   tar -xzf edx-weather-linux.tar.gz
   cd edx-weather
   ./install.sh
   ```

| Command | Installs to | For |
|---|---|---|
| `./install.sh` | `~/.local/bin/edx-weather` | just you, no sudo |
| `sudo ./install.sh --system` | `/usr/local/bin/edx-weather` | everyone on the PC |
| `./install.sh --uninstall` | | removes it (add `sudo` and `--system` for a system install) |

**`edx-weather: command not found`?** `~/.local/bin` isn't on your PATH yet. The installer prints the exact line to add to `~/.bashrc` or `~/.zshrc`. Then open a new terminal.

**Running it without installing:** `python3 edx-weather`

---

## Use it

### The live board

Run `edx-weather`. The board fills the terminal and refreshes itself.

| Key | Does |
|---|---|
| **1 – 6** | Glasgow, London, New York, Tokyo, Sydney, Los Angeles |
| **m** | My location |
| **r** | Refresh now |
| **u** | Switch °C / °F (and km/h / mph) |
| **q** or **Ctrl+C** | Quit. Your terminal is restored exactly as it was. |

### Options

| Command | Does |
|---|---|
| `edx-weather Tokyo` | opens on a place by name |
| `edx-weather 4` | opens on place button 4 |
| `edx-weather me` | opens on your location |
| `edx-weather -f` / `--fahrenheit` | °F and mph |
| `edx-weather --once` | prints the board once and exits (also the default when the output isn't a terminal, for example piped to a file) |
| `edx-weather --no-color` | plain text; `NO_COLOR=1` works too |
| `edx-weather --version` | shows the version |
| `edx-weather --help` | all options |

Options combine: `edx-weather me -f --once`.

### Weather in every new terminal

Add this to the end of `~/.bashrc` (or `~/.zshrc`):
```bash
edx-weather --once
```
If you use **gromfetch** from [E_DX's Arch install script](https://github.com/Edx-X11/E_DX-s-Arch-install-Script), put it on the line after gromfetch.

### In a status bar or script

```bash
edx-weather Glasgow --once --no-color | head -n 3
```

---

## Settings

Your last place and units are saved in:
```
~/.config/edx-weather/settings.json
```
The app honours `$XDG_CONFIG_HOME` if you've set it. Delete the file to reset.

---

## "My location"

Your approximate area comes from your IP address, via E_DX's [My Location Worker](My-Location-Worker). On a VPN, it shows the VPN's location. If the Worker can't be reached, the app shows the place in your time zone instead.

---

## Safety

- **Locked-down requests:** HTTPS only, no redirects, a time limit and a size limit on every reply.
- **Terminal codes are stripped:** escape and control codes are removed from everything it shows. A bad or hacked data source can't change your terminal's title, colours or keyboard.
- **Numbers are checked:** they must be real numbers in sensible ranges.
- **Nothing is stored** except your settings file.

---

## Make it yours

The data addresses are the `WORKER` and `PAGES` lines near the top of the `edx-weather` script. Point them at [your own copy](Running-Your-Own-Copy) if you run one.
