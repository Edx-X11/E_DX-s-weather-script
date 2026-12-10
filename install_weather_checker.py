import os
import shutil
import subprocess
import sys

REPO_URL = "https://github.com/Edx-X11/E_DX-s-weather-script"
DEST_FOLDER = "E_DX-s-weather-script"


def main():
    if shutil.which("git") is None:
        sys.exit("git isn't installed. Install it first (Arch: sudo pacman -S git).")
    if os.path.exists(DEST_FOLDER):
        sys.exit(f"Destination folder '{DEST_FOLDER}' already exists. Delete it or run this from another folder.")

    print("Cloning repository...")
    try:
        subprocess.run(["git", "clone", REPO_URL, DEST_FOLDER], check=True)
    except subprocess.CalledProcessError as e:
        shutil.rmtree(DEST_FOLDER, ignore_errors=True)
        sys.exit(f"Clone failed: {e}")

    print("Installing dependencies...")
    req = os.path.join(DEST_FOLDER, "requirements.txt")
    try:
        # Use the same Python that runs this script, so the packages land where it will look
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", req], check=True)
    except subprocess.CalledProcessError:
        # The code is fine; only pip refused (Arch, Debian and Fedora block system-wide pip)
        print("\npip couldn't install the dependencies. Install them with your package manager instead:")
        print("  Arch:   sudo pacman -S python-pyqt5 python-requests")
        print("  Ubuntu: sudo apt install python3-pyqt5 python3-requests")
        print("  Fedora: sudo dnf install python3-qt5 python3-requests")
        print("or use a virtual environment (see the README).")
        sys.exit(1)

    print(f"\nInstallation successful! Run:  cd {DEST_FOLDER} && python3 weather_checker_gui.py")


if __name__ == "__main__":
    main()
