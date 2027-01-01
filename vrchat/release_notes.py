# Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
"""Writes the GitHub release notes for a version from CHANGELOG.md.

    python3 vrchat/release_notes.py 1.0.0 > notes.md

Takes the "## Weather Board <version>" section and adds the downloads table.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r"\d+\.\d+\.\d+", sys.argv[1]):
        sys.exit("usage: release_notes.py <version, e.g. 1.0.0>")
    version = sys.argv[1]
    text = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
    match = re.search(rf"^## Weather Board {re.escape(version)}\b[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not match:
        sys.exit(f"CHANGELOG.md has no '## Weather Board {version}' section: add one first")
    body = match.group(1).strip()
    print(f"""{body}

### Downloads

| File | For |
|---|---|
| `EDX-WeatherBoard.unitypackage` | VRChat world (Unity 2022.3.22f1, Worlds SDK 3.10.4+) |
| `EDX-Assets-folder.zip` | VRChat world: unzip and drag the `EDX Assets` folder into Unity |
| `com.edx-x11.weatherboard-*.zip` | the VCC package itself (or add `https://edx-x11.github.io/E_DX-s-weather-script/vpm.json` to VCC / ALCOM) |
| `EDX-Live-Weather_*_x64-setup.exe` | **Windows 10/11 app, easiest:** installs for just you, no admin needed |
| `EDX-Live-Weather_*_x64.msi` | Windows 10/11 app as an MSI, for installing on every account or deploying |
| `EDX-Live-Weather_*_x64_portable.exe` | Windows 10/11 app with no install: run it from anywhere |
| `EDX-Live-Weather_*_mac.dmg` | macOS 11 or newer app, for Apple silicon and Intel |
| `EDX-Weather-Windows.zip` | Windows 10/11 Edge-window version, signable as EDX_X11 (the original) |
| `edx-weather-linux.tar.gz` | Linux terminal app |
| `edx-live-weather-*-chrome.zip` | browser extension for Chrome, Edge, Brave and Opera (unzip, then **Load unpacked**) |
| `edx-live-weather-*-firefox.xpi` | browser extension for Firefox, signed by Mozilla: open it in Firefox to install (when this release has one) |
| `edx-live-weather-*-firefox.zip` | browser extension for Firefox, unsigned (for checking, or **Load Temporary Add-on**) |
| `SHA256SUMS` | checksums for all of the above |

Setup for every platform is in the [README](https://github.com/Edx-X11/E_DX-s-weather-script#readme).

Open source under the GNU GPL v3.0, by EDX_X11. Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0).""")


if __name__ == "__main__":
    main()
