#!/bin/bash
# Part of EDX Live Weather, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
#
# Tests the built Mac app for real: opens the disk image, starts the app, waits for its window, and reads the words
# on it to see that the weather arrived. GitHub runs it after every build.   ./test-app-mac.sh out/*.dmg
set -euo pipefail
cd "$(dirname "$0")"
dmg=$1; shots=test-screenshots; mkdir -p "$shots"
at=$(mktemp -d)
hdiutil attach "$dmg" -nobrowse -readonly -mountpoint "$at" >/dev/null
trap 'pkill -x edx-live-weather 2>/dev/null || true; hdiutil detach "$at" -force >/dev/null 2>&1 || true' EXIT
app="$at/EDX Live Weather.app"
codesign --verify --deep --strict "$app"
lipo -info "$app/Contents/MacOS/edx-live-weather" | grep -q 'x86_64 arm64'
[ -L "$at/Applications" ]
echo "PASS  the disk image: the app, signed for this Mac, for both kinds of Mac"

cat > /tmp/look.swift <<'SWIFT'
// Finds the app's window, and reads the words in a picture of it.
import AppKit
import Vision
if CommandLine.arguments[1] == "window" {
    let all = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as! [[String: Any]]
    for w in all where (w[kCGWindowOwnerName as String] as? String ?? "").lowercased().contains("weather") {
        let b = w[kCGWindowBounds as String] as! [String: Any]
        if (b["Width"] as! Double) > 300 { print(w[kCGWindowNumber as String]!) ; exit(0) }
    }
    exit(1)
}
let image = NSImage(contentsOfFile: CommandLine.arguments[2])!.cgImage(forProposedRect: nil, context: nil, hints: nil)!
let ask = VNRecognizeTextRequest()
ask.recognitionLevel = .accurate
try! VNImageRequestHandler(cgImage: image).perform([ask])
for o in ask.results ?? [] { print(o.topCandidates(1).first!.string) }
SWIFT
swiftc -o /tmp/look /tmp/look.swift

open "$app"
for _ in $(seq 1 40); do id=$(/tmp/look window) && break; sleep 1; done
[ -n "${id:-}" ] || { echo "FAIL  no window opened"; screencapture -x "$shots/no-window.png"; exit 1; }
echo "PASS  the window opened"
for i in $(seq 1 12); do
  sleep 3
  screencapture -x -o -l "$id" "$shots/mac.png" || screencapture -x "$shots/mac.png"
  /tmp/look words "$shots/mac.png" > "$shots/words.txt"
  grep -qi 'humidity' "$shots/words.txt" && grep -qE '[0-9]+ ?°' "$shots/words.txt" && break
  [ "$i" -lt 12 ] || { cat "$shots/words.txt"; echo "FAIL  the weather never arrived"; exit 1; }
done
echo "PASS  the weather arrived:"; head -12 "$shots/words.txt" | sed 's/^/      /'
pgrep -x edx-live-weather >/dev/null
echo "PASS  still running"
