# E_DX Weather for Windows (by EDX_X11)

The VRChat weather board as a Windows desktop app. It has the same layout, colours and buttons, and gets its weather from the same places:
- **My location** comes from your Cloudflare Worker.
- **The 6 places** come from `weather.json` on GitHub Pages. Until that's published, the app asks Open-Meteo for them directly.

## Install

Keep all the files together in one folder.

1. **Sign it, once:** double-click **`Sign App.cmd`**. It creates your EDX_X11 code-signing certificate on this PC and signs the app's script. Windows asks you to trust "EDX_X11": choose **Yes**.
2. **Make the shortcuts:** double-click **`Create Shortcut.cmd`**. It puts **E_DX Weather** on your Desktop and in the Start menu.
3. **Pin it (optional):** open the app, right-click its taskbar icon and choose **Pin to taskbar**.

## Signing as EDX_X11

- **The certificate lives in your Windows store** (Current User → Personal) and is called EDX_X11. Its private key can't be exported, so it can't be copied off your PC.
- **Changed scripts are refused:** once `Create-Shortcut.ps1` is signed, `Create Shortcut.cmd` runs it under PowerShell's **AllSigned** policy. If anyone changes the script, Windows refuses to run it.
- **Only your PC trusts it.** A self-made certificate is trusted on your PC only. Other people see "unknown publisher" unless they import `EDX_X11.cer`, the public part, which is saved next to the scripts. To be trusted everywhere you'd need a paid code-signing certificate from a certificate authority.
- **Re-sign after updates:** run `Sign App.cmd` again whenever you update the app.

## Security

- **Sandboxed:** it runs inside Edge's browser sandbox, in its own Edge profile, with extensions and sync off. It can't read your files or run programs, and nothing from your normal browsing reaches it.
- **Locked-down page:** a Content-Security-Policy lets the page run only its own script, which is pinned by its fingerprint, and talk only to the three weather hosts. Anything else is blocked by Edge.
- **Remote data is checked:** text loses control and text-direction characters and is length-limited. Numbers must be real and sane. Replies must arrive within 15 seconds, be under 256 KB, and not redirect anywhere.
- **Tamper checks before install:** before making shortcuts, the script checks that `index.html` matches its SHA-256 fingerprint, and that Edge is genuinely signed by Microsoft.
- **Your choices stay local:** your chosen place and units are saved in the app's own Edge profile, on this PC only. A tampered value is ignored.

**My location** sends your IP address to your own Cloudflare Worker, which stores nothing. With a VPN on, the app shows the VPN's location.

## If you move the folder

Run `Create Shortcut.cmd` again. To remove the app, delete the shortcuts, this folder and `%LOCALAPPDATA%\EDX_X11\EDX Weather`.

## For developers

After changing `index.html`, run `python3 vrchat/build.py windows`. It refreshes both fingerprints. Then re-sign with `Sign App.cmd`.
