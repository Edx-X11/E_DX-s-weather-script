# Classic Weather Checker

The original E_DX weather app, from before the boards: add places, pick one, see its weather. It lives in the repo's root folder.

| File | What it is |
|---|---|
| `weather_checker_gui.py` | the window version (PyQt5) |
| `weather_checker.py` | the terminal version |
| `install_weather_checker.py` | installs the Python packages it needs |
| `requirements.txt` | the package list |

It uses **[OpenWeatherMap](https://openweathermap.org/)**, so you need a free API key. The newer boards don't: they use Open-Meteo through GitHub.

---

## 1. Get an API key

1. Sign up at [openweathermap.org](https://home.openweathermap.org/users/sign_up).
2. Open **My API keys** and copy your key.
3. **Wait:** new keys can take an hour or two to start working. Until then you'll see "invalid API key".

Give the app your key in **one** of these ways:
- **A file:** put it in a file called **`api_key.txt`** next to the scripts. This also works when you start the app from a menu.
- **An environment variable:** `export OPENWEATHERMAP_API_KEY=your_key_here`, for example in `~/.bashrc`.

`api_key.txt` is listed in `.gitignore`, so it never gets committed by accident.

## 2. Install

Get the code:
```bash
git clone https://github.com/Edx-X11/E_DX-s-weather-script.git
cd E_DX-s-weather-script
```

Then install the packages:

| System | Command |
|---|---|
| Any (quick) | `python3 install_weather_checker.py` |
| Arch | `sudo pacman -S python-pyqt5 python-requests` |
| Ubuntu / Debian | `sudo apt install python3-pyqt5 python3-requests` |
| Fedora | `sudo dnf install python3-qt5 python3-requests` |
| openSUSE | `sudo zypper install python3-qt5 python3-requests` |

**Or in a virtual environment** (any system):
```bash
python3 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Already installed if** you used [E_DX's Arch install script](https://github.com/Edx-X11/E_DX-s-Arch-install-Script): run `edx-weather` or open **E_DX Weather** from the app menu.

## 3. Run

```bash
python3 weather_checker_gui.py      # window
python3 weather_checker.py          # terminal
```

Type places as `City` or `City,CountryCode`, for example `Glasgow`, `Paris,FR` or `Portland,US`. Your saved places are kept in `locations.txt` next to the script.

## Problems

| Problem | Fix |
|---|---|
| "invalid API key" / 401 | New keys take up to 2 hours. Check for spaces in `api_key.txt`. |
| "city not found" | Add the country code: `Springfield,US`. |
| `No module named PyQt5` | Install it (table above), or use the terminal version. |
| The window won't open over SSH | Use `weather_checker.py`. |
