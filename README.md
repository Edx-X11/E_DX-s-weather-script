# E_DX's Weather Script

A simple weather checker that uses [OpenWeatherMap](https://openweathermap.org/). It comes in two versions:

| File | What it is |
|---|---|
| `weather_checker_gui.py` | Window app (PyQt5): add places, pick one, click **Check Weather** (or double-click it) |
| `weather_checker.py` | Terminal version of the same thing |
| `install_weather_checker.py` | One-step installer: clones this repo and installs the dependencies |

Saved places are kept in `locations.txt` next to the script.

## 1. Get an API key

Sign up at [openweathermap.org](https://home.openweathermap.org/users/sign_up) and copy your API key
(new keys can take an hour or two to start working). Then do **one** of these:

- put the key in a file called `api_key.txt` next to the scripts (works from the app menu too), or
- set it in your shell: `export OPENWEATHERMAP_API_KEY=your_key_here`

## 2. Install

### Quick install

```bash
python3 install_weather_checker.py
```

### Arch Linux

```bash
sudo pacman -S python-pyqt5 python-requests git
git clone https://github.com/Edx-X11/E_DX-s-weather-script.git
cd E_DX-s-weather-script
```

> If you used [E_DX's Arch install script](https://github.com/Edx-X11/E_DX-s-Arch-install-Script), this is already installed:
> run `edx-weather` or open **E_DX Weather** from the app menu.

### Other distros

| Distro | Command |
|---|---|
| Ubuntu / Debian | `sudo apt install python3-pyqt5 python3-requests git` |
| Fedora | `sudo dnf install python3-qt5 python3-requests git` |
| openSUSE | `sudo zypper install python3-qt5 python3-requests git` |

Then clone the repo as shown above.

### Any system, with a virtual environment

```bash
git clone https://github.com/Edx-X11/E_DX-s-weather-script.git
cd E_DX-s-weather-script
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Run

```bash
python3 weather_checker_gui.py    # window version
python3 weather_checker.py        # terminal version
```

Type places as `City` or `City,CountryCode`, for example `London` or `Paris,FR`.

## VRChat weather board

Want this weather in a VRChat world? See [`vrchat/`](vrchat/README.md): a live board with a one-click Unity setup tool.
