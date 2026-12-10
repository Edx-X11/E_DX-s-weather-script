# Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
"""Builds E_DX Weather for each platform (by EDX_X11).

    python3 vrchat/build.py unity      -> dist/EDX-WeatherBoard.unitypackage   (VRChat world board)
    python3 vrchat/build.py vpm        -> dist/vpm.json + dist/vpm/*.zip        (VRChat Creator Companion package)
    python3 vrchat/build.py windows    -> dist/EDX-Weather-Windows.zip         (desktop app)
    python3 vrchat/build.py linux      -> dist/edx-weather-linux.tar.gz        (terminal app)
    python3 vrchat/build.py all        -> all three, plus dist/SHA256SUMS
    python3 vrchat/build.py check      -> only verify the Windows security fingerprints

The Windows build refreshes the app's two fingerprints first: the script hash in
index.html's Content-Security-Policy and index.html's SHA-256 in Create-Shortcut.ps1.
That changes Create-Shortcut.ps1, so sign it afterwards with "Sign App.cmd" (EDX_X11).
"""
import base64
import hashlib
import os
import re
import subprocess
import sys
import tarfile
import json
import shutil
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(os.path.dirname(HERE), "dist")
DESKTOP = os.path.join(HERE, "desktop-app")
TERMINAL = os.path.join(HERE, "terminal")
WINDOWS_FILES = ["index.html", "edx-weather.ico", "Create-Shortcut.ps1", "Create Shortcut.cmd",
                 "Sign-WindowsApp.ps1", "Sign App.cmd", "README.md"]
LINUX_FILES = ["edx-weather", "install.sh", "README.md"]
VPM_SOURCE = os.path.join(HERE, "vpm", "com.edx-x11.weatherboard")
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
    listing = dict(LISTING, packages={name: {"versions": {version: entry}}})
    with open(os.path.join(DIST, "vpm.json"), "w", encoding="utf-8") as f:
        json.dump(listing, f, indent=2, ensure_ascii=False)
    print(f"  VCC listing: {LISTING['url']}")
    print(f"  Add to VCC:  vcc://vpm/addRepo?url={LISTING['url']}")
    return zip_path


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    builders = {"unity": build_unity, "vpm": build_vpm, "windows": build_windows, "linux": build_linux}
    if target == "check":
        sys.exit(0 if windows_fingerprints_ok() else "Windows fingerprints are out of date: run build.py windows")
    if target not in (*builders, "all"):
        sys.exit(__doc__)
    os.makedirs(DIST, exist_ok=True)
    made = []
    for name in (builders if target == "all" else [target]):
        print(f"Building {name}...")
        made.append(builders[name]())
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
