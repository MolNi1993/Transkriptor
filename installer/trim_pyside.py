"""Entfernt aus PySide6 alles, was Transkriptor nicht braucht (QML, Designer, Werkzeuge ...).

Behalten werden nur QtCore/QtGui/QtWidgets/QtNetwork, die noetigen Qt-DLLs und vier Plugins.
Aufruf:  python installer/trim_pyside.py <site-packages>
"""

import os
import shutil
import sys

KEEP_DLLS = {"qt6core.dll", "qt6gui.dll", "qt6widgets.dll", "qt6network.dll", "pyside6.abi3.dll",
             "msvcp140.dll", "msvcp140_1.dll", "msvcp140_2.dll", "vcruntime140.dll",
             "vcruntime140_1.dll", "concrt140.dll"}
KEEP_PYD = {"qtcore.pyd", "qtgui.pyd", "qtwidgets.pyd", "qtnetwork.pyd"}
KEEP_PLUGINS = {"platforms/qwindows.dll", "platforms/qoffscreen.dll",
                "styles/qmodernwindowsstyle.dll", "imageformats/qico.dll"}
KEEP_DIRS = {"plugins", "support"}


def trim(site_packages: str) -> None:
    root = os.path.join(site_packages, "PySide6")
    before = _size(root)
    for name in os.listdir(root):
        path = os.path.join(root, name)
        low = name.lower()
        if os.path.isdir(path):
            if low not in KEEP_DIRS:
                shutil.rmtree(path)
            continue
        if low.endswith(".dll") and low not in KEEP_DLLS:
            os.remove(path)
        elif low.endswith(".pyd") and low not in KEEP_PYD:
            os.remove(path)
        elif low.endswith((".exe", ".pyi", ".json", ".txt", ".lib")):
            os.remove(path)
    plugins = os.path.join(root, "plugins")
    for group in os.listdir(plugins):
        gpath = os.path.join(plugins, group)
        for f in os.listdir(gpath):
            if f"{group}/{f}".lower() not in KEEP_PLUGINS:
                os.remove(os.path.join(gpath, f))
        if not os.listdir(gpath):
            os.rmdir(gpath)
    shiboken = os.path.join(site_packages, "shiboken6")
    for f in os.listdir(shiboken):
        if f.lower().endswith(".pyi"):
            os.remove(os.path.join(shiboken, f))
    print(f"PySide6: {before / 1e6:.0f} MB -> {_size(root) / 1e6:.0f} MB")


def _size(path: str) -> int:
    return sum(os.path.getsize(os.path.join(b, f)) for b, _, fs in os.walk(path) for f in fs)


if __name__ == "__main__":
    trim(sys.argv[1])
