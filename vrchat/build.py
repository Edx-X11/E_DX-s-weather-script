"""Builds E_DX Weather for each platform (by EDX_X11).

    python3 vrchat/build.py unity      -> dist/EDX-WeatherBoard.unitypackage   (VRChat world board)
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
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(os.path.dirname(HERE), "dist")
DESKTOP = os.path.join(HERE, "desktop-app")
TERMINAL = os.path.join(HERE, "terminal")
WINDOWS_FILES = ["index.html", "edx-weather.ico", "Create-Shortcut.ps1", "Create Shortcut.cmd",
                 "Sign-WindowsApp.ps1", "Sign App.cmd", "README.md"]
LINUX_FILES = ["edx-weather", "install.sh", "README.md"]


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


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    builders = {"unity": build_unity, "windows": build_windows, "linux": build_linux}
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
        for path in sorted(os.listdir(DIST)):
            if path != "SHA256SUMS":
                sums.write(f"{hashlib.sha256(open(os.path.join(DIST, path), 'rb').read()).hexdigest()}  {path}\n")
    print("\nBuilt:")
    for path in made:
        print(f"  {os.path.relpath(path, os.path.dirname(HERE))}  ({os.path.getsize(path):,} bytes)")


if __name__ == "__main__":
    main()
