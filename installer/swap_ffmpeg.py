"""Ersetzt das FFmpeg der PyAV-Wheels durch das selbst gebaute (siehe build_ffmpeg.sh).

Aufruf: swap_ffmpeg.py <site-packages> <ordner mit den neuen DLLs>

PyAV-Module verweisen auf Namen mit angehaengter Pruefsumme (avcodec-63-<hash>.dll). Die Verweise werden
auf die normalen Namen (avcodec-63.dll) umgeschrieben. Die sind kuerzer und passen an dieselbe Stelle.
Danach wird geprueft, dass jede benoetigte Funktion in den neuen DLLs vorhanden ist.
"""
import glob
import os
import re
import shutil
import sys

import pefile

site, new_dir = sys.argv[1], sys.argv[2]
libs = os.path.join(site, "av.libs")
new = {os.path.basename(p): p for p in glob.glob(os.path.join(new_dir, "*.dll"))}
names = {}
for old in os.listdir(libs):
    m = re.fullmatch(r"((?:av|sw)[a-z]+-\d+)-[0-9a-f]{32}\.dll", old)
    if m:
        names[old] = m.group(1) + ".dll"
missing = set(names.values()) - set(new)
if len(names) != 7 or missing:
    sys.exit(f"FFmpeg-Dateien passen nicht zusammen: {sorted(names)} / fehlt: {sorted(missing)}")

for pyd in glob.glob(os.path.join(site, "av", "**", "*.pyd"), recursive=True):
    with open(pyd, "rb") as f:
        data = f.read()
    for old, short in names.items():
        a = old.encode() + b"\0"
        data = data.replace(a, short.encode().ljust(len(a), b"\0"))
    with open(pyd, "wb") as f:
        f.write(data)

shutil.rmtree(libs)
os.makedirs(libs)
for short in names.values():
    shutil.copyfile(new[short], os.path.join(libs, short))

exports = {n: {e.name for e in pefile.PE(p).DIRECTORY_ENTRY_EXPORT.symbols} for n, p in new.items()}
count = 0
for path in glob.glob(os.path.join(site, "av", "**", "*.pyd"), recursive=True) + [new[n] for n in names.values()]:
    for entry in getattr(pefile.PE(path), "DIRECTORY_ENTRY_IMPORT", []):
        dll = entry.dll.decode()
        if re.search(r"-[0-9a-f]{32}\.dll$", dll):
            sys.exit(f"{os.path.basename(path)} verweist noch auf {dll}")
        if dll in exports:
            lost = {i.name for i in entry.imports} - exports[dll]
            if lost:
                sys.exit(f"{dll}: es fehlen {sorted(lost)}")
            count += len(entry.imports)
print(f"    FFmpeg getauscht, {count} Verweise geprueft, {sum(os.path.getsize(p) for p in new.values()) / 1e6:.1f} MB")
