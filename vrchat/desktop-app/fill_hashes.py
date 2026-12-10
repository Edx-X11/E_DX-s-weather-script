"""Fills index.html's SHA-256 into Create-Shortcut.ps1 (run after update_csp.py; build.py does both).
Changing the .ps1 breaks its EDX_X11 signature, so re-run Sign App.cmd afterwards."""
import hashlib, os, re
here = os.path.dirname(os.path.abspath(__file__))
page_hash = hashlib.sha256(open(os.path.join(here, "index.html"), "rb").read()).hexdigest().upper()
ps_path = os.path.join(here, "Create-Shortcut.ps1")
ps = open(ps_path, encoding="utf-8", newline="").read()
new = re.sub(r"\$ExpectedPageHash = '[^']*'", f"$ExpectedPageHash = '{page_hash}'", ps, count=1)
if new != ps:
    open(ps_path, "w", encoding="utf-8", newline="").write(new)
print("index.html SHA-256:", page_hash)
