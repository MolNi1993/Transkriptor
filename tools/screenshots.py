"""Erzeugt die Bildschirmfotos fuer die README (ohne Bildschirm, Qt offscreen).

Aufruf:  python tools/screenshots.py <demo-aufnahmen> <demo-ziel> <bilderordner> [modell]
Die Demo-Aufnahmen sollten synthetisch sein (tools/make_test_media.py).
"""

import os
import sys
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
tmp = tempfile.mkdtemp(prefix="transkriptor-shots-")
os.environ.setdefault("TRANSKRIPTOR_CONFIG_DIR", os.path.join(tmp, "cfg"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from PySide6.QtCore import QEventLoop, QTimer  # noqa: E402
from PySide6.QtGui import QFont, QPainter, QPixmap, QColor  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from transkriptor import i18n, settings  # noqa: E402
import transkriptor.app as appmod  # noqa: E402


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def main():
    rec_dir, out_dir, img_dir = sys.argv[1:4]
    model = sys.argv[4] if len(sys.argv) > 4 else "small"
    os.makedirs(img_dir, exist_ok=True)
    app = QApplication(sys.argv[:1])
    app.setFont(QFont("Noto Sans", 10))
    appmod.message = lambda *a, **k: "ok"
    cfg = settings.load()
    cfg.update({"model": model, "device": "cpu", "diarize": True, "timestamps": True,
                "out_dir": out_dir, "rec_language": "auto"})
    i18n.set_language("de")
    win = appmod.MainWindow(cfg)
    win.resize(920, 820)
    win.show()
    win.add_paths([os.path.join(rec_dir, n) for n in sorted(os.listdir(rec_dir))])
    win.start()
    while win.is_running():
        wait(300)
    wait(300)
    shot = lambda w, name: w.grab().save(os.path.join(img_dir, name))
    shot(win, "hauptfenster.png")

    win.open_settings()
    dlg = win.settings_dialog
    # Windows-Ansicht des GPU-Bereichs (unter Linux sind diese Knoepfe ausgeblendet)
    dlg.btn_gpu_install.setVisible(True)
    dlg.btn_gpu_remove.setVisible(True)
    dlg.resize(620, dlg.height())
    dlg._fit()
    wait(200)
    shot(dlg, "einstellungen.png")
    dlg.lang_toggle.setChecked(True)
    wait(200)
    dlg.adjustSize()
    wait(200)
    shot(dlg, "einstellungen-sprachen.png")
    dlg.lang_toggle.setChecked(False)

    # Sprachvarianten: frischer Zustand (Protokoll leer), damit nichts Deutsches mehr sichtbar ist
    win.log_view.clear()
    win.progress.setValue(0)
    win.set_status("status_ready")
    for code in ("en", "ar", "zh", "hi", "ru", "ur"):
        win.change_language(code)
        wait(200)
        shot(win, f"hauptfenster-{code}.png")
    win.change_language("de")

    # Streifen: vier weitere Sprachen untereinander (oberer Fensterteil, Originalgroesse)
    tiles = [QPixmap(os.path.join(img_dir, f"hauptfenster-{c}.png")) for c in ("zh", "hi", "ru", "ur")]
    w, h = tiles[0].width(), 300
    canvas = QPixmap(w, h * 4 + 3 * 10)
    canvas.fill(QColor("#c9ced9"))
    p = QPainter(canvas)
    for i, t in enumerate(tiles):
        p.drawPixmap(0, i * (h + 10), t.copy(0, 0, w, h))
    p.end()
    canvas.save(os.path.join(img_dir, "sprachen.png"))
    for code in ("zh", "hi", "ru", "ur"):
        os.remove(os.path.join(img_dir, f"hauptfenster-{code}.png"))
    win.close()
    print("ok")


if __name__ == "__main__":
    main()
