# Mac App

The same board in its own window, for **macOS 11 and newer**. One download covers Apple silicon and Intel Macs.

> Available from **release 1.2.0**.

## Install

1. Download `EDX-Live-Weather_<version>_mac.dmg` from the [latest release](https://github.com/Edx-X11/E_DX-s-weather-script/releases/latest) and open it.
2. Drag **EDX Live Weather** onto **Applications**.
3. Open it.

**The first time, macOS says it can't check the app.** That's because it isn't signed with a certificate paid for from Apple. Press **Done**, open **System Settings → Privacy & Security**, scroll down and press **Open Anyway**. You only do this once.

To check the download first, compare `shasum -a 256` of the file with the line in `SHA256SUMS`.

## Using it

- Six place buttons, **My location**, **Refresh**, °C/°F, and a sun/moon button for light or dark.
- It follows your Mac's light or dark setting until you choose.
- Your place, units and theme are remembered.
- Links open in your own browser. The window can't be sent to another website.

## Uninstall

Drag the app from Applications to the Bin. Its settings are in `~/Library/WebKit/com.edx-x11.liveweather`.

## Build it yourself

You need Apple's command line tools (`xcode-select --install`), [Rust](https://rustup.rs/) and [Node.js](https://nodejs.org/).

```sh
git clone https://github.com/Edx-X11/E_DX-s-weather-script.git
cd E_DX-s-weather-script/vrchat/windows-app
rustup target add aarch64-apple-darwin x86_64-apple-darwin
npm install
npm run build:mac
```

The app is then in `src-tauri/target/universal-apple-darwin/release/bundle/macos/`. It shares its code with the [Windows app](Building-the-Windows-App).
