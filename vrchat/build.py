# Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
"""Builds E_DX Weather for each platform (by EDX_X11).

    python3 vrchat/build.py unity      -> dist/EDX-WeatherBoard.unitypackage   (VRChat world board)
    python3 vrchat/build.py vpm        -> dist/vpm.json + dist/vpm/*.zip        (VRChat Creator Companion package)
    python3 vrchat/build.py windows    -> dist/EDX-Weather-Windows.zip         (desktop app)
    python3 vrchat/build.py linux      -> dist/edx-weather-linux.tar.gz        (terminal app)
    python3 vrchat/build.py extension  -> dist/edx-live-weather-<v>-chrome.zip and -firefox.zip (browser extension)
    python3 vrchat/build.py all        -> all of them, plus dist/SHA256SUMS
    python3 vrchat/build.py check      -> only verify the Windows security fingerprints

The Windows build refreshes the app's two fingerprints first: the script hash in
index.html's Content-Security-Policy and index.html's SHA-256 in Create-Shortcut.ps1.
That changes Create-Shortcut.ps1, so sign it afterwards with "Sign App.cmd" (EDX_X11).
"""
import base64
import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile
import json
import shutil
import tempfile
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(os.path.dirname(HERE), "dist")
DESKTOP = os.path.join(HERE, "desktop-app")
TERMINAL = os.path.join(HERE, "terminal")
WINDOWS_FILES = ["index.html", "edx-weather.ico", "Create-Shortcut.ps1", "Create Shortcut.cmd",
                 "Sign-WindowsApp.ps1", "Sign App.cmd", "README.md"]
LINUX_FILES = ["edx-weather", "install.sh", "README.md"]
VPM_SOURCE = os.path.join(HERE, "vpm", "com.edx-x11.weatherboard")
EXTENSION = os.path.join(HERE, "browser-extension")
EXTENSION_FILES = ["background.js", "popup-extra.js", "options.html", "options.css", "options.js"]
FIREFOX_ID = "edx-live-weather@edx-x11.github.io"
WEATHER_HOSTS = "https://edx-weather.m-simpson-unix.workers.dev https://edx-x11.github.io https://api.open-meteo.com"
# Where GitHub Pages serves the VCC listing and package zips (forks: change this)
PAGES_BASE = "https://edx-x11.github.io/E_DX-s-weather-script"
LISTING = {"name": "E_DX Packages", "id": "com.edx-x11.vpm", "author": "EDX_X11",
           "url": PAGES_BASE + "/vpm.json", "packages": {}}


def run(*cmd):
    subprocess.run([sys.executable, *cmd], check=True)


def windows_fingerprints_ok(verbose=True):
    html = open(os.path.join(DESKTOP, "index.html"), "rb").read()
    scripts = re.findall(rb"<script>(.*?)</script>", html, re.S)
    script_hash = base64.b64encode(hashlib.sha256(scripts[0]).digest()).decode() if len(scripts) == 1 else None
    csp_ok = script_hash is not None and f"'sha256-{script_hash}'".encode() in html
    ps = open(os.path.join(DESKTOP, "Create-Shortcut.ps1"), encoding="utf-8").read()
    page_ok = f"$ExpectedPageHash = '{hashlib.sha256(html).hexdigest().upper()}'" in ps
    if verbose:
        print(f"  CSP script hash matches:         {csp_ok}")
        print(f"  Create-Shortcut.ps1 page hash:   {page_ok}")
    return csp_ok and page_ok


def build_unity():
    run(os.path.join(HERE, "build_unitypackage.py"))
    src = os.path.join(HERE, "EDX-WeatherBoard.unitypackage")
    dst = os.path.join(DIST, "EDX-WeatherBoard.unitypackage")
    with open(src, "rb") as a, open(dst, "wb") as b:
        b.write(a.read())
    # The same files as a plain folder to drag into Unity's Project window
    # (skips Unity's package importer entirely)
    folder_zip = os.path.join(DIST, "EDX-Assets-folder.zip")
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(os.path.join(HERE, "unity", "Assets", "EDX Assets"), os.path.join(tmp, "EDX Assets"))
        _deterministic_zip(tmp, folder_zip)
    print(f"  {os.path.relpath(folder_zip, os.path.dirname(HERE))}")
    return dst


def build_windows():
    run(os.path.join(DESKTOP, "update_csp.py"))
    run(os.path.join(DESKTOP, "fill_hashes.py"))
    if not windows_fingerprints_ok():
        sys.exit("Windows fingerprints don't match after updating them")
    dst = os.path.join(DIST, "EDX-Weather-Windows.zip")
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for name in WINDOWS_FILES:
            z.write(os.path.join(DESKTOP, name), f"EDX Weather/{name}")
    print("  Note: Create-Shortcut.ps1 in this build is unsigned. Run 'Sign App.cmd' on your PC to sign it as EDX_X11.")
    return dst


def build_linux():
    script = os.path.join(TERMINAL, "edx-weather")
    compile(open(script, encoding="utf-8").read(), script, "exec")   # syntax check, nothing written
    dst = os.path.join(DIST, "edx-weather-linux.tar.gz")
    with tarfile.open(dst, "w:gz") as t:
        for name in LINUX_FILES:
            info = t.gettarinfo(os.path.join(TERMINAL, name), f"edx-weather/{name}")
            info.mode = 0o755 if name in ("edx-weather", "install.sh") else 0o644
            info.uid = info.gid = 0
            info.uname = info.gname = "root"
            with open(os.path.join(TERMINAL, name), "rb") as f:
                t.addfile(info, f)
    return dst


def _deterministic_zip(src_dir, dst):
    """Same files in, same bytes out, so the zip's SHA-256 in vpm.json only changes when the package does."""
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(src_dir):
            dirs.sort()
            for name in sorted(files):
                full = os.path.join(root, name)
                info = zipfile.ZipInfo(os.path.relpath(full, src_dir).replace(os.sep, "/"), date_time=(1980, 1, 1, 0, 0, 0))
                info.external_attr = 0o644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                with open(full, "rb") as f:
                    z.writestr(info, f.read())


# ---- Older versions from GitHub releases --------------------------------------------------------------------------
# The site only hosts the newest zip of each package, so the listing would otherwise lose every older version the
# moment a new one is released, and VCC would refuse any project that still pins it ("Packages Missing").
# Every release keeps its zip as a release file, so each older version is listed with that permanent link.

def _github_json(url):
    """One GitHub API call. Uses GITHUB_TOKEN when the workflow provides it (a higher rate limit)."""
    request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                   "User-Agent": "edx-vpm-listing"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def _download(url):
    # No token here: release downloads redirect to a storage host that refuses a second sign-in.
    request = urllib.request.Request(url, headers={"User-Agent": "edx-vpm-listing"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def _add_released_versions(packages, repo):
    """Adds every released version of these packages that isn't listed yet, linked to its GitHub release zip."""
    repo = os.environ.get("GITHUB_REPOSITORY", repo)
    names = set(packages)
    added = 0
    try:
        releases, page = [], 1
        while True:
            batch = _github_json("https://api.github.com/repos/%s/releases?per_page=100&page=%d" % (repo, page))
            releases += batch
            if len(batch) < 100:
                break
            page += 1
    except Exception as e:   # the newest versions are still listed; only the older ones are missing this time
        print("  note: couldn't read %s's releases (%s); listing the newest versions only" % (repo, e))
        return 0
    zip_name = re.compile(r"^(?P<name>[a-z0-9_.-]+)-(?P<version>\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?)\.zip$")
    for release in releases:
        if release.get("draft"):
            continue
        for asset in release.get("assets", []):
            m = zip_name.match(asset.get("name", ""))
            if not m or m.group("name") not in names:
                continue
            versions = packages[m.group("name")]["versions"]
            if m.group("version") in versions:
                continue
            try:
                data = _download(asset["browser_download_url"])
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    manifest = json.loads(z.read("package.json").decode("utf-8-sig"))
            except Exception as e:
                print("  note: skipped %s (%s)" % (asset["name"], e))
                continue
            if manifest.get("name") != m.group("name") or manifest.get("version") != m.group("version"):
                print("  note: skipped %s (its package.json says %s %s)" % (asset["name"], manifest.get("name"),
                                                                            manifest.get("version")))
                continue
            versions[m.group("version")] = dict(manifest, url=asset["browser_download_url"],
                                                zipSHA256=hashlib.sha256(data).hexdigest())
            added += 1
    print("  older versions listed from GitHub releases: %d" % added)
    return added


def build_vpm():
    manifest = json.load(open(os.path.join(VPM_SOURCE, "package.json"), encoding="utf-8"))
    name, version = manifest["name"], manifest["version"]
    out_dir = os.path.join(DIST, "vpm")
    os.makedirs(out_dir, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        pkg = os.path.join(tmp, name)
        shutil.copytree(VPM_SOURCE, pkg)
        # The board's scripts, copied into Assets/ by the package's installer
        shutil.copytree(os.path.join(HERE, "unity", "Assets"), os.path.join(pkg, "Installer~", "Assets"))
        zip_name = f"{name}-{version}.zip"
        zip_path = os.path.join(out_dir, zip_name)
        _deterministic_zip(pkg, zip_path)
    if manifest.get("url") != f"{PAGES_BASE}/vpm/{zip_name}":
        sys.exit(f"package.json 'url' should be {PAGES_BASE}/vpm/{zip_name} (update it with the version)")
    entry = dict(manifest, url=f"{PAGES_BASE}/vpm/{zip_name}",
                 zipSHA256=hashlib.sha256(open(zip_path, "rb").read()).hexdigest())
    packages = {name: {"versions": {version: entry}}}
    _add_released_versions(packages, "Edx-X11/E_DX-s-weather-script")
    listing = dict(LISTING, packages=packages)
    with open(os.path.join(DIST, "vpm.json"), "w", encoding="utf-8") as f:
        json.dump(listing, f, indent=2, ensure_ascii=False)
    print(f"  VCC listing: {LISTING['url']}")
    print(f"  Add to VCC:  vcc://vpm/addRepo?url={LISTING['url']}")
    return zip_path


def weather_version():
    """The release's version: $VERSION when the release workflow sets it, else the newest in CHANGELOG.md."""
    v = os.environ.get("VERSION", "").strip()
    if not v:
        with open(os.path.join(os.path.dirname(HERE), "CHANGELOG.md"), encoding="utf-8") as f:
            m = re.search(r"^## Weather Board (\d+\.\d+\.\d+)", f.read(), re.M)
        v = m.group(1) if m else "1.0.0"
    if not re.fullmatch(r"\d+\.\d+\.\d+", v):
        sys.exit(f"Odd version {v!r}")
    return v


def build_extension():
    """The browser extension for Chrome, Edge, Brave, Opera and Firefox. Its popup is the same board page as the
    Edge and Windows apps (desktop-app/index.html): build.py splits its style and script into files, because an
    extension may only run scripts from its own files."""
    page = open(os.path.join(DESKTOP, "index.html"), encoding="utf-8").read()
    style = re.search(r"<style>(.*?)</style>", page, re.S).group(1)
    script = re.search(r"<script>(.*?)</script>", page, re.S).group(1)
    markup = re.search(r"<body>(.*?)<script>", page, re.S).group(1)
    # Firefox asks before My location sends anything (popup-extra.js answers this call)
    gate = "  async function loadMe() {\n    try {"
    if script.count(gate) != 1:
        sys.exit("desktop-app/index.html changed: build_extension needs its loadMe() to start with 'try {'")
    script = script.replace(gate, "  async function loadMe() {\n"
                            "    if (globalThis.edxLocationAllowed && !(await globalThis.edxLocationAllowed())) { myFailed = true; return; }\n"
                            "    try {")
    version = weather_version()
    common = {
        "manifest_version": 3,
        "name": "EDX Live Weather",
        "version": version,
        "description": "Live weather in your toolbar: current weather, a 3-day forecast, 6 places and My location. "
                       "The same board as the VRChat world. Open source, no tracking.",
        "homepage_url": "https://github.com/Edx-X11/E_DX-s-weather-script",
        "icons": {str(n): f"icons/icon-{n}.png" for n in (16, 32, 48, 96, 128)},
        "action": {"default_popup": "popup.html", "default_title": "EDX Live Weather",
                   "default_icon": {str(n): f"icons/icon-{n}.png" for n in (16, 32, 48)}},
        "options_ui": {"page": "options.html", "open_in_tab": False},
        "permissions": ["storage", "alarms"],
        "content_security_policy": {"extension_pages":
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
            f"connect-src {WEATHER_HOSTS}; base-uri 'none'; form-action 'none'; object-src 'none'"},
    }
    browsers = {
        "chrome": dict(common, background={"service_worker": "background.js"}, minimum_chrome_version="110"),
        "firefox": dict(common, background={"scripts": ["background.js"]}, browser_specific_settings={"gecko": {
            "id": FIREFOX_ID, "strict_min_version": "140.0",
            "data_collection_permissions": {"required": ["none"], "optional": ["locationInfo"]}}}),
    }
    popup = ("<!DOCTYPE html>\n<!-- Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.\n"
             "     Made by vrchat/build.py from desktop-app/index.html: edit that page, not this one. -->\n"
             '<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="referrer" content="no-referrer">\n'
             '<title>EDX Live Weather</title>\n<link rel="icon" id="favicon">\n<link rel="stylesheet" href="board.css">\n'
             f'</head>\n<body>{markup}<script src="popup-extra.js"></script>\n<script src="board.js"></script>\n</body>\n</html>\n')
    # the board is a 1200 x 840 canvas that scales to the window; a popup can be at most 800 x 600
    css = style.strip() + "\n  /* the extension's popup */\n  html, body { width: 640px; height: 448px; }\n"
    made = []
    for name, manifest in browsers.items():
        with tempfile.TemporaryDirectory() as tmp:
            for f in EXTENSION_FILES:
                shutil.copy(os.path.join(EXTENSION, f), tmp)
            shutil.copytree(os.path.join(EXTENSION, "icons"), os.path.join(tmp, "icons"))
            shutil.copy(os.path.join(os.path.dirname(HERE), "LICENSE"), tmp)
            with open(os.path.join(tmp, "popup.html"), "w", encoding="utf-8") as f:
                f.write(popup)
            with open(os.path.join(tmp, "board.css"), "w", encoding="utf-8") as f:
                f.write(css)
            with open(os.path.join(tmp, "board.js"), "w", encoding="utf-8") as f:
                f.write("// Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.\n"
                        "// Made by vrchat/build.py from desktop-app/index.html: edit that page, not this file.\n" + script.strip() + "\n")
            with open(os.path.join(tmp, "manifest.json"), "w", encoding="utf-8") as f:
                json.dump(manifest, f, indent=2, ensure_ascii=False)
            out = os.path.join(DIST, f"edx-live-weather-{version}-{name}.zip")
            _deterministic_zip(tmp, out)
            made.append(out)
    return made


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    builders = {"unity": build_unity, "vpm": build_vpm, "windows": build_windows, "linux": build_linux,
                "extension": build_extension}
    if target == "check":
        sys.exit(0 if windows_fingerprints_ok() else "Windows fingerprints are out of date: run build.py windows")
    if target not in (*builders, "all"):
        sys.exit(__doc__)
    os.makedirs(DIST, exist_ok=True)
    made = []
    for name in (builders if target == "all" else [target]):
        print(f"Building {name}...")
        result = builders[name]()
        made.extend(result if isinstance(result, list) else [result])
    with open(os.path.join(DIST, "SHA256SUMS"), "w") as sums:
        for root, _, files in os.walk(DIST):
            for name in sorted(files):
                rel = os.path.relpath(os.path.join(root, name), DIST).replace(os.sep, "/")
                if rel != "SHA256SUMS":
                    sums.write(f"{hashlib.sha256(open(os.path.join(root, name), 'rb').read()).hexdigest()}  {rel}\n")
    print("\nBuilt:")
    for path in made:
        print(f"  {os.path.relpath(path, os.path.dirname(HERE))}  ({os.path.getsize(path):,} bytes)")


if __name__ == "__main__":
    main()
