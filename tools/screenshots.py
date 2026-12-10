"""Erzeugt die README-Bildschirmfotos je Sprache (ohne Bildschirm, Qt offscreen).

Aufruf:  python tools/screenshots.py <demo-aufnahmen> <demo-ziel> <bilderordner> <sprache> [modell]
         python tools/screenshots.py --rtl <bilderordner>        (nur die arabische Ansicht)
Ergebnis in <bilderordner>/<sprache>/: main.png, settings.png, settings-languages.png
und die Ausgaben (TXT/PDF) im Demo-Ziel. Gleiche Bildgroessen: tools/equalize_images.py.
"""

import os
import sys
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
tmp = tempfile.mkdtemp(prefix="transkriptor-shots-")
os.environ.setdefault("TRANSKRIPTOR_CONFIG_DIR", os.path.join(tmp, "cfg"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from PySide6.QtCore import QEventLoop, QTimer  # noqa: E402
from PySide6.QtGui import QFont  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from transkriptor import i18n, settings  # noqa: E402
import transkriptor.app as appmod  # noqa: E402

WIN_SIZE = (920, 820)


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def make_app():
    app = QApplication(sys.argv[:1])
    app.setFont(QFont("Noto Sans", 10))
    appmod.message = lambda *a, **k: "ok"
    return app


def run_language(rec_dir, out_dir, img_dir, lang, model):
    os.makedirs(os.path.join(img_dir, lang), exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)
    app = make_app()  # noqa: F841
    cfg = settings.load()
    cfg.update({"model": model, "device": "cpu", "diarize": True, "timestamps": True,
                "out_dir": out_dir, "rec_language": "auto", "ui_language": lang})
    i18n.set_language(lang)
    win = appmod.MainWindow(cfg)
    win.resize(*WIN_SIZE)
    win.show()
    win.add_paths([os.path.join(rec_dir, n) for n in sorted(os.listdir(rec_dir))])
    win.start()
    while win.is_running():
        wait(300)
    wait(300)
    win.grab().save(os.path.join(img_dir, lang, "main.png"))

    win.open_settings()
    dlg = win.settings_dialog
    dlg.btn_gpu_install.setVisible(True)   # Windows-Ansicht des GPU-Bereichs
    dlg.btn_gpu_remove.setVisible(True)
    dlg.resize(620, dlg.height())
    dlg._fit()
    wait(200)
    dlg.grab().save(os.path.join(img_dir, lang, "settings.png"))
    dlg.lang_toggle.setChecked(True)
    wait(200)
    dlg.resize(620, dlg.height())
    dlg._fit()
    wait(200)
    dlg.grab().save(os.path.join(img_dir, lang, "settings-languages.png"))
    win.close()


def run_rtl(rec_dir, img_dir):
    app = make_app()  # noqa: F841
    cfg = settings.load()
    cfg.update({"model": "large-v3", "device": "auto", "diarize": True, "timestamps": True,
                "rec_language": "auto", "ui_language": "ar"})
    win = appmod.MainWindow(cfg)
    win.change_language("ar")
    win.resize(*WIN_SIZE)
    win.show()
    win.add_paths([os.path.join(rec_dir, n) for n in sorted(os.listdir(rec_dir))])
    wait(300)
    os.makedirs(os.path.join(img_dir, "shared"), exist_ok=True)
    win.grab().save(os.path.join(img_dir, "shared", "main-ar.png"))
    win.close()


if __name__ == "__main__":
    if sys.argv[1] == "--rtl":
        run_rtl(sys.argv[2], sys.argv[3])
    else:
        run_language(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4],
                     sys.argv[5] if len(sys.argv) > 5 else "small")
    print("ok")
