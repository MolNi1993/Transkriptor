"""Statische Pruefung des Linux-Pakets (build/linux/stage).

Prueft fuer jede Programmdatei und Bibliothek: Architektur, benoetigte glibc- und libstdc++-Version und ob alle
Abhaengigkeiten im Paket liegen oder zu den Systembibliotheken aus SYSTEM_LIBS gehoeren. Ausserdem: Pflichtdateien,
keine GPL-Teile im FFmpeg, keine privaten Dateien.

Aufruf:  python tools/check_linux_bundle.py build/linux/stage      (benoetigt readelf)
"""
import os
import re
import subprocess
import sys

MAX_GLIBC, MAX_GLIBCXX = (2, 34), (3, 4, 29)
# muss das System mitbringen (Paketnamen fuer Debian/Ubuntu: installer/linux/control)
SYSTEM_LIBS = {
    "ld-linux-x86-64.so.2", "libc.so.6", "libm.so.6", "libdl.so.2", "librt.so.1", "libpthread.so.0", "libutil.so.1", "libresolv.so.2",
    "libcrypt.so.1", "libstdc++.so.6", "libgcc_s.so.1", "libz.so.1", "libzstd.so.1", "libbrotlidec.so.1", "libbrotlicommon.so.1",
    "libGL.so.1", "libEGL.so.1", "libX11.so.6", "libxcb.so.1", "libglib-2.0.so.0", "libgthread-2.0.so.0", "libfontconfig.so.1",
    "libfreetype.so.6", "libdbus-1.so.3", "libgssapi_krb5.so.2",
    "libXau.so.6", "libffi.so.8",  # ueber libxcb bzw. glib immer vorhanden
}
# nur fuer das Aussehen unter GTK-Arbeitsumgebungen; fehlt GTK, nimmt Qt sein eigenes Aussehen
OPTIONAL = {"libqgtk3.so"}
REQUIRED = ["transkriptor", "python/bin/python3.12", "app/transkriptor/__main__.py", "app/transkriptor/linux.py",
            "models/diarization/segmentation.onnx", "models/diarization/embedding.onnx", "fonts/NotoSans-Regular.ttf",
            "fonts/NotoSansSC-Regular.otf", "licenses/OFL-1.1.txt", "THIRD_PARTY_NOTICES.md", "LICENSE"]
FORBIDDEN = re.compile(r"(^|/)(edition\.json|lib(x264|x265|SvtAv1Enc|mp3lame)[^/]*|_dbm\.[^/]*|_tkinter\.[^/]*)$")


def tool(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def version(text):
    return tuple(int(x) for x in text.split("."))


def main(stage):
    problems, elf = [f"fehlt: {r}" for r in REQUIRED if not os.path.exists(os.path.join(stage, r))], {}
    for base, _, files in os.walk(stage):
        for name in files:
            path = os.path.join(base, name)
            rel = os.path.relpath(path, stage)
            if FORBIDDEN.search(rel):
                problems.append(f"gehoert nicht hinein: {rel}")
            if os.path.islink(path):
                continue
            with open(path, "rb") as fh:
                if fh.read(4) == b"\x7fELF":
                    elf[rel] = path
    bundled = {os.path.basename(r) for r in elf}
    glibc = glibcxx = (0,)
    for rel, path in elf.items():
        if "X86-64" not in tool("readelf", "-h", path):
            problems.append(f"nicht x86-64: {rel}")
        dynamic, versions = tool("readelf", "-d", path), tool("readelf", "-V", path)
        for name in re.findall(r"\(NEEDED\).*\[(.+?)\]", dynamic):
            if name not in SYSTEM_LIBS and name not in bundled and os.path.basename(rel) not in OPTIONAL:
                problems.append(f"{rel} braucht {name} (nicht gefunden)")
        for v in map(version, re.findall(r"Name: GLIBC_([0-9.]+)", versions)):
            glibc = max(glibc, v)
            if v > MAX_GLIBC:
                problems.append(f"{rel} braucht glibc {v}")
        for v in map(version, re.findall(r"Name: GLIBCXX_([0-9.]+)", versions)):
            glibcxx = max(glibcxx, v)
            if v > MAX_GLIBCXX:
                problems.append(f"{rel} braucht GLIBCXX {v}")
    sys.path[:0] = [os.path.join(stage, "app")]
    test = subprocess.run([os.path.join(stage, "python/bin/python3.12"), "-I", "-B", "-c",
                           "import av, transkriptor, sys; from av._core import library_meta; "
                           "bad = {n: m['license'] for n, m in library_meta.items() if 'LGPL version 2.1' not in m['license']}; "
                           "sys.exit(f'falsche FFmpeg-Lizenz: {bad}' if bad or not library_meta else 0)"], capture_output=True, text=True)
    if test.returncode:
        problems.append((test.stderr or "Python startet nicht").strip()[-400:])
    print(f"    {len(elf)} Programmdateien, glibc {'.'.join(map(str, glibc))}, GLIBCXX {'.'.join(map(str, glibcxx))}")
    for p in sorted(set(problems)):
        print("  -", p)
    print("    in Ordnung" if not problems else f"    {len(set(problems))} Probleme")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "build/linux/stage"))
