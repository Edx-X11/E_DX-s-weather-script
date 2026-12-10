#!/usr/bin/env bash
# Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
# Installs E_DX Weather for the terminal (by EDX_X11).
#   ./install.sh            -> ~/.local/bin/edx-weather (just you, no sudo)
#   sudo ./install.sh --system -> /usr/local/bin/edx-weather (everyone)
#   ./install.sh --uninstall   (add --system if you installed it that way)
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="${HOME}/.local/bin"
action=install
for arg in "$@"; do
  case "$arg" in
    --system) dest=/usr/local/bin ;;
    --uninstall) action=uninstall ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

if [[ "$action" == uninstall ]]; then
  rm -f -- "$dest/edx-weather"
  echo "Removed $dest/edx-weather (your settings stay in ~/.config/edx-weather)."
  exit 0
fi

command -v python3 >/dev/null || { echo "python3 is needed (Arch: sudo pacman -S python)." >&2; exit 1; }
install -Dm755 "$here/edx-weather" "$dest/edx-weather"
echo "Installed $dest/edx-weather"
case ":$PATH:" in
  *":$dest:"*) ;;
  *) echo "Note: $dest isn't on your PATH. Add this to ~/.bashrc:  export PATH=\"$dest:\$PATH\"" ;;
esac
echo "Run: edx-weather            (live board; keys 1-6, m, r, u, q)"
echo "     edx-weather --once     (print once, e.g. in ~/.bashrc under gromfetch)"
