"""Entfernt aus dem Linux-Paket alles, was Transkriptor nicht braucht.

Aus PySide6 bleiben QtCore/QtGui/QtWidgets/QtNetwork, die Plugins aus KEEP_PLUGINS und deren Bibliotheken; aus Python
verschwinden Tk, Terminalfunktionen, Tests und die Paketverwaltung.

Aufruf:  python installer/linux/trim.py <stage>
"""
import glob
import os
import re
import shutil
import subprocess
import sys

KEEP_MODULES = {"QtCore", "QtGui", "QtWidgets", "QtNetwork"}
KEEP_PLUGINS = ["platforms/libqxcb.so", "platforms/libqwayland.so", "platforms/libqoffscreen.so",
                "platformthemes/*.so", "platforminputcontexts/libcompose*.so", "platforminputcontexts/libibus*.so",
                "wayland-shell-integration/libxdg-shell.so", "wayland-decoration-client/*.so",
                "imageformats/libqico.so", "imageformats/libqsvg.so", "iconengines/libqsvgicon.so"]
# _dbm haengt an Berkeley DB (Sleepycat-Lizenz)
DROP_EXTENSIONS = ("_tkinter", "_dbm", "_curses", "_curses_panel", "readline", "_xxtestfuzz", "xxsubtype", "ossaudiodev")
DROP_STDLIB = ("ensurepip", "idlelib", "lib2to3", "tkinter", "turtledemo", "test", "curses", "pydoc_data", "turtle.py")


def size(path):
    return sum(os.lstat(os.path.join(b, f)).st_size for b, _, fs in os.walk(path) for f in fs)


def remove(path):
    if os.path.isdir(path) and not os.path.islink(path):
        shutil.rmtree(path)
    elif os.path.lexists(path):
        os.remove(path)


def needed(path):
    out = subprocess.run(["readelf", "-d", path], check=True, capture_output=True, text=True).stdout
    return re.findall(r"\(NEEDED\).*\[(.+?)\]", out)


def trim_pyside(site):
    root = os.path.join(site, "PySide6")
    qt = os.path.join(root, "Qt")
    for name in os.listdir(root):
        module = re.fullmatch(r"(Qt\w+)\.abi3\.so", name)
        keep = (module and module.group(1) in KEEP_MODULES) or name in ("Qt", "support", "__init__.py", "_config.py", "_git_pyside_version.py") \
            or name.startswith("libpyside6.abi3.so")
        if not keep:
            remove(os.path.join(root, name))
    for name in os.listdir(qt):
        if name not in ("lib", "plugins"):
            remove(os.path.join(qt, name))
    plugins = os.path.join(qt, "plugins")
    wanted = {p for pattern in KEEP_PLUGINS for p in glob.glob(os.path.join(plugins, pattern))}
    for pattern in KEEP_PLUGINS:
        if not glob.glob(os.path.join(plugins, pattern)):
            sys.exit(f"Qt-Plugin fehlt: {pattern}")
    for path in glob.glob(os.path.join(plugins, "*", "*")):
        if path not in wanted:
            remove(path)
    for folder in os.listdir(plugins):
        if not os.listdir(os.path.join(plugins, folder)):
            os.rmdir(os.path.join(plugins, folder))
    # nur Qt-Bibliotheken behalten, die ein Modul oder Plugin (auch ueber Umwege) braucht
    lib, keep, todo = os.path.join(qt, "lib"), set(), [*wanted, *glob.glob(os.path.join(root, "*.so*"))]
    while todo:
        for name in needed(todo.pop()):
            path = os.path.join(lib, name)
            if name not in keep and os.path.exists(path):
                keep.add(name)
                todo.append(path)
    for name in os.listdir(lib):
        if name not in keep:
            remove(os.path.join(lib, name))


def trim_python(python):
    lib = os.path.join(python, "lib", "python3.12")
    for name in DROP_STDLIB:
        remove(os.path.join(lib, name))
    for name in DROP_EXTENSIONS:
        for path in glob.glob(os.path.join(lib, "lib-dynload", f"{name}.*.so")):
            os.remove(path)
    for name in os.listdir(os.path.join(python, "lib")):
        if name != "python3.12":
            remove(os.path.join(python, "lib", name))
    for name in os.listdir(os.path.join(python, "bin")):
        if name != "python3.12":
            remove(os.path.join(python, "bin", name))
    for name in ("include", "share"):
        remove(os.path.join(python, name))
    for path in glob.glob(os.path.join(lib, "config-*")):
        remove(path)
    site = os.path.join(lib, "site-packages")
    for pattern in ("pip", "pip-*", "sherpa_onnx/include"):
        for path in glob.glob(os.path.join(site, pattern)):
            remove(path)
    for base, folders, files in os.walk(site):
        folders[:] = [f for f in folders if not (f in ("tests", "test") and (remove(os.path.join(base, f)) or True))]
        for name in files:
            if name.endswith((".pyi", ".pyx", ".pxd", ".c", ".h", ".a")):
                os.remove(os.path.join(base, name))


if __name__ == "__main__":
    stage = sys.argv[1]
    before = size(stage)
    trim_pyside(os.path.join(stage, "python", "lib", "python3.12", "site-packages"))
    trim_python(os.path.join(stage, "python"))
    print(f"    {before / 1e6:.0f} MB -> {size(stage) / 1e6:.0f} MB")
