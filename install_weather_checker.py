import os
import sys
import subprocess
import shutil
import requests

def clone_repo(repo_url, dest_folder):
    subprocess.run(["git", "clone", repo_url, dest_folder], check=True)

def install_dependencies():
    subprocess.run(["pip", "install", "PyQt5"], check=True)

def main():
    # Set your GitHub repository URL here
    repo_url = "https://github.com/Edx-X11/E_DX-s-weather-script"
    dest_folder = "E_DX-s-weather-script"
    
    if os.path.exists(dest_folder):
        print(f"Destination folder '{dest_folder}' already exists. Delete or choose a different name.")
        sys.exit(1)

    try:
        print("Cloning repository...")
        clone_repo(repo_url, dest_folder)
        
        print("Installing dependencies...")
        install_dependencies()
        
        print("Installation successful!")
    except Exception as e:
        print("Installation failed:", e)
        if os.path.exists(dest_folder):
            shutil.rmtree(dest_folder)
        sys.exit(1)

if __name__ == "__main__":
    main()