# Building From Source

How to build every download yourself with `vrchat/build.py`, what each target makes, and how the GitHub workflows use it.

**You need:** Python 3.8 or newer. Nothing else: no Unity, no pip packages. The installable Windows app is the exception; it has [its own guide](Building-the-Windows-App).

---

## Commands

From the repo root:

```bash
python3 vrchat/build.py all        # everything below + SHA256SUMS
python3 vrchat/build.py unity      # the .unitypackage and the folder zip
python3 vrchat/build.py vpm        # the VCC package zip and listing
python3 vrchat/build.py windows    # the Edge-window app zip
python3 vrchat/build.py linux      # the terminal app tarball
python3 vrchat/build.py check      # only check the Windows security fingerprints
```

Everything goes into **`dist/`**, which git ignores.

---

## Targets

### `unity`
| Output | What |
|---|---|
| `dist/EDX-WeatherBoard.unitypackage` | Unity's package format, built **without Unity**: a gzipped tar with a folder per asset GUID containing `asset`, `asset.meta` and `pathname`, in the same layout Unity writes |
| `dist/EDX-Assets-folder.zip` | the `EDX Assets` folder, ready to drag into Unity |

Built from `vrchat/unity/Assets/EDX Assets/`. The asset GUIDs come from the `.meta` files, so they stay the same across builds and install methods.

### `vpm`
| Output | What |
|---|---|
| `dist/vpm/com.edx-x11.weatherboard-<version>.zip` | the VCC package |
| `dist/vpm.json` | the VCC listing (id `com.edx-x11.vpm`), including the zip's SHA-256 |

- **What's inside:** the package from `vrchat/vpm/com.edx-x11.weatherboard/`, plus the board files in `Installer~/Assets`.
- **Reproducible:** fixed timestamps, sorted entries and fixed permissions make the zip **byte-for-byte reproducible**. The same source always gives the same SHA-256, which VCC checks.
- **Safety check:** the build **stops** if `package.json`'s `url` doesn't match its `version`, which catches the most common release mistake.

### `windows`
| Output | What |
|---|---|
| `dist/EDX-Weather-Windows.zip` | the [Edge-window app](Windows-Edge-Window-App) |

Before zipping it refreshes the security fingerprints:
- **`update_csp.py`** puts the SHA-256 of the page's script into its Content-Security-Policy.
- **`fill_hashes.py`** puts the page's SHA-256 into `Create-Shortcut.ps1`.

**Sign again after building:** run `Sign App.cmd`, because the script changed.

### `linux`
| Output | What |
|---|---|
| `dist/edx-weather-linux.tar.gz` | `edx-weather/` with the app, `install.sh` and a README, with Unix permissions set |

### `check`
Verifies the fingerprints are current, without building:
```
  CSP script hash matches:         True
  Create-Shortcut.ps1 page hash:   True
```
It exits with an error if either is out of date. GitHub runs this on every change, so a page edit without `build.py windows` gets caught.

### `all`
All of the above, plus **`dist/SHA256SUMS`** for every file.

---

## The GitHub workflows

| Workflow | When | What |
|---|---|---|
| **Build weather apps** (`build-apps.yml`) | every push or PR touching `vrchat/`, or by hand | **Ubuntu job:** `check` + `all`, uploads every file as artifacts. **Windows job:** builds the [Windows app](Building-the-Windows-App), runs its unit tests and real-machine tests, and uploads the app, screenshots and lock files. |
| **VRChat weather board data** (`vrchat-weather.yml`) | every 30 min, pushes to `vrchat/`, by hand | makes `weather.json`, runs `build.py vpm`, publishes both and the status page to GitHub Pages |
| **Release weather apps** (`release.yml`) | by hand, with a version | builds and tests everything, then publishes a GitHub release. See [Releases and Versions](Releases-and-Versions). |

**Find a build:** **Actions → Build weather apps →** a run **→ Artifacts**.

---

## Repo layout

```
E_DX-s-weather-script/
├── weather_checker_gui.py, weather_checker.py    classic app
├── install_weather_checker.py, requirements.txt
├── CHANGELOG.md, CONTRIBUTING.md, LICENSE, README.md
├── vrchat/
│   ├── cities.txt                    the 48 places
│   ├── generate_weather_json.py      makes weather.json
│   ├── build.py                      the build tool (this page)
│   ├── build_unitypackage.py         writes .unitypackage files
│   ├── release_notes.py              release notes from CHANGELOG.md
│   ├── unity/Assets/EDX Assets/Weather Board/   the VRChat board
│   ├── vpm/com.edx-x11.weatherboard/            the VCC package
│   ├── desktop-app/                  the board page + Edge-window app
│   ├── windows-app/                  the installable Windows app (Tauri)
│   ├── terminal/                     the Linux terminal app
│   ├── location-worker/              the Cloudflare Worker
│   ├── pages/                        the GitHub Pages status page
│   └── docs/                         images for the README
└── .github/workflows/                build-apps, vrchat-weather, release
```
