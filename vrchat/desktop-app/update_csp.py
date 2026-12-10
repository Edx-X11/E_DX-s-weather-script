"""Puts the sha256 of index.html's inline script into its Content-Security-Policy.
Run after any change to the script (build.py runs it for you)."""
import base64, hashlib, os, re, sys
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
html = open(path, encoding="utf-8").read()
scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
if len(scripts) != 1:
    sys.exit(f"expected exactly one inline <script>, found {len(scripts)}")
digest = base64.b64encode(hashlib.sha256(scripts[0].encode("utf-8")).digest()).decode()
new = re.sub(r"script-src 'sha256-[^']*'", f"script-src 'sha256-{digest}'", html, count=1)
if new != html:
    open(path, "w", encoding="utf-8", newline="").write(new)
print(f"CSP script hash: sha256-{digest}")
