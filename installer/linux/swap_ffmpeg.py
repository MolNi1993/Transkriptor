"""Ersetzt das FFmpeg der PyAV-Wheels (Linux) durch das selbst gebaute (siehe installer/build_ffmpeg.sh).

Aufruf: swap_ffmpeg.py <site-packages> <ordner mit den neuen Bibliotheken>

PyAV-Module verweisen auf Namen mit angehaengter Pruefsumme (libavcodec-<hash>.so.63.1.102). patchelf schreibt die
Verweise auf die normalen Namen (libavcodec.so.63) um. Danach wird geprueft, dass jede benoetigte Funktion in den neuen
Bibliotheken vorhanden ist.
"""
import glob
import os
import re
import shutil
import subprocess
import sys

site, new_dir = sys.argv[1], sys.argv[2]
libs = os.path.join(site, "av.libs")
new = {f: os.path.join(new_dir, f) for f in os.listdir(new_dir) if ".so." in f}


def run(*cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout


names = {}
for old in os.listdir(libs):
    m = re.fullmatch(r"(lib(?:av|sw)[a-z]+)-[0-9a-f]+(\.so\.\d+)[0-9.]*", old)
    if m:
        names[old] = m.group(1) + m.group(2)
if len(names) != 7 or set(names.values()) != set(new):
    sys.exit(f"FFmpeg-Dateien passen nicht zusammen: {sorted(names)} / {sorted(new)}")

modules = glob.glob(os.path.join(site, "av", "**", "*.so"), recursive=True)
for path in modules:
    args = [x for old, short in names.items() for x in ("--replace-needed", old, short)]
    run("patchelf", *args, path)

shutil.rmtree(libs)
os.makedirs(libs)
for name, path in new.items():
    shutil.copyfile(path, os.path.join(libs, name))
    os.chmod(os.path.join(libs, name), 0o755)
    run("patchelf", "--set-rpath", "$ORIGIN", os.path.join(libs, name))


def symbols(path, defined):
    """Namen samt Versionsangabe (avcodec_open2@LIBAVCODEC_63) aus der dynamischen Symboltabelle."""
    out = set()
    for line in run("nm", "-D", "--defined-only" if defined else "--undefined-only", path).splitlines():
        out.add(line.split()[-1].replace("@@", "@"))
    return out


exported = set().union(*(symbols(os.path.join(libs, n), True) for n in new))
count = 0
for path in modules + [os.path.join(libs, n) for n in new]:
    needed = {s for s in symbols(path, False) if re.search(r"@LIB(AV|SW)", s)}
    if needed - exported:
        sys.exit(f"{os.path.basename(path)}: es fehlen {sorted(needed - exported)}")
    linked = run("patchelf", "--print-needed", path).split()
    if any(re.search(r"-[0-9a-f]{6,}\.so", n) for n in linked):
        sys.exit(f"{os.path.basename(path)} verweist noch auf eine alte Bibliothek: {linked}")
    count += len(needed)
if not count:
    sys.exit("Pruefung fand keine Verweise auf FFmpeg")
print(f"    FFmpeg getauscht, {count} Verweise geprueft, {sum(os.path.getsize(p) for p in new.values()) / 1e6:.1f} MB")
