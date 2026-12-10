# Part of E_DX's Weather Script, (c) EDX_X11. Open source under the GNU GPL v3.0: see LICENSE.
"""Packs vrchat/unity/Assets into EDX-WeatherBoard.unitypackage (no Unity needed).

A .unitypackage is a gzipped tar with one folder per asset, named by the
asset's GUID, holding 'asset' (the file), 'asset.meta' and 'pathname'.
GUIDs come from each file's .meta, so re-importing updates the same assets.
"""
import io
import os
import re
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.join(HERE, "unity")
OUT = os.path.join(HERE, "EDX-WeatherBoard.unitypackage")


def add_bytes(tar, name, data):
    info = tarfile.TarInfo(name)
    info.size = len(data)
    info.mtime = int(time.time())
    info.mode = 0o644
    tar.addfile(info, io.BytesIO(data))


def main():
    entries = []
    for dirpath, dirnames, filenames in os.walk(os.path.join(PROJECT, "Assets")):
        dirnames.sort()
        for name in sorted(dirnames) + sorted(f for f in filenames if not f.endswith(".meta")):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, PROJECT).replace(os.sep, "/")
            meta = full + ".meta"
            if not os.path.exists(meta):
                raise SystemExit(f"missing .meta for {rel}")
            guid = re.search(r"^guid: ([0-9a-f]{32})$", open(meta).read(), re.M).group(1)
            entries.append((rel, full, meta, guid))

    with tarfile.open(OUT, "w:gz") as tar:
        for rel, full, meta, guid in entries:
            add_bytes(tar, f"{guid}/pathname", rel.encode())
            add_bytes(tar, f"{guid}/asset.meta", open(meta, "rb").read())
            if os.path.isfile(full):
                add_bytes(tar, f"{guid}/asset", open(full, "rb").read())
    print(f"Wrote {OUT} ({os.path.getsize(OUT)} bytes, {len(entries)} assets)")
    for rel, *_ in entries:
        print("  " + rel)


if __name__ == "__main__":
    main()
