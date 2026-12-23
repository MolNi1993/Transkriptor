"""Erzeugt die Bildschirmfotos fuer die README direkt aus der Oberflaeche (alle genau gleich gross).

Es werden nur erfundene Beispieldaten gezeigt: eigener, leerer Datenordner, erfundene Dateinamen, Pfade und
Adressen. Dialoge stehen mittig ueber dem abgedunkelten Hauptfenster.

    python tools/screenshots.py <bilderordner> <sprache>      main, running, remote, settings, settings-languages,
                                                              first-start und transcript.pdf
                                                              (unter Linux: nur linux und linux-remote)
    python tools/screenshots.py --rtl <bilderordner>          shared/main-ar.png
    python tools/screenshots.py --pdf <datei.pdf> <bild.png>  Ausschnitt der PDF-Ausgabe (benoetigt pdftoppm)
"""

import datetime
import os
import subprocess
import sys
import tempfile
import time

W, H, RATIO = 1400, 900, 1.5
HOME = tempfile.mkdtemp(prefix="transkriptor-shots-")
os.environ["TRANSKRIPTOR_CONFIG_DIR"] = os.path.join(HOME, "cfg")
os.environ["TRANSKRIPTOR_DATA_DIR"] = os.path.join(HOME, "data")
os.environ["TRANSKRIPTOR_REMOTE_LOCAL"] = "1"   # Server nur auf 127.0.0.1
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from PySide6.QtCore import QEventLoop, QRectF, Qt, QTimer  # noqa: E402
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPalette, QPen, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication, QLabel  # noqa: E402

LINUX = sys.platform.startswith("linux")
SEP = "/" if LINUX else "\\"
FILES = {
    "de": (["Besprechung.mp4", "Interview.mp3", "Vorlesung.mkv", "Sprachnotiz.m4a", "Webinar.webm"], r"D:\Transkripte"),
    "fr": (["Réunion.mp4", "Entretien.mp3", "Cours.mkv", "Note vocale.m4a", "Webinaire.webm"], r"D:\Transcriptions"),
    "en": (["Meeting.mp4", "Interview.mp3", "Lecture.mkv", "Voice note.m4a", "Webinar.webm"], r"D:\Transcripts"),
}
TALK = {
    "de": [(0, 1, "Guten Morgen, ich möchte heute kurz über den Zeitplan für das neue Projekt sprechen."),
           (6, 2, "Gerne. Wir haben noch nicht entschieden, ob die Präsentation am Dienstag oder am Donnerstag stattfindet."),
           (13, 1, "Ich würde den Donnerstag vorschlagen, weil der große Raum dann frei ist."),
           (18, 2, "Das klingt vernünftig. Dann trage ich das gleich ins Protokoll ein."),
           (23, 1, "Sehr gut. Gibt es sonst noch offene Punkte?"),
           (27, 2, "Ja, das Budget für die zweite Phase muss noch bis Ende Oktober geklärt werden."),
           (33, 1, "Dazu schicke ich morgen eine Übersicht an alle."),
           (37, 2, "Danke, dann sind wir für heute fertig.")],
    "fr": [(0, 1, "Bonjour, je voudrais parler rapidement du calendrier du nouveau projet."),
           (5, 2, "Volontiers. Nous n’avons pas encore décidé si la présentation aura lieu mardi ou jeudi."),
           (11, 1, "Je proposerais jeudi, parce que la grande salle est libre ce jour-là."),
           (16, 2, "Cela me semble raisonnable. Je le note tout de suite dans le compte rendu."),
           (21, 1, "Très bien. Y a-t-il encore des points à régler ?"),
           (25, 2, "Oui, le budget de la deuxième phase doit être fixé avant la fin du mois d’octobre."),
           (31, 1, "J’enverrai demain un récapitulatif à tout le monde."),
           (35, 2, "Merci, nous avons donc terminé pour aujourd’hui.")],
    "en": [(0, 1, "Good morning, I would like to talk briefly about the schedule for the new project."),
           (6, 2, "Sure. We haven’t decided yet whether the presentation is on Tuesday or on Thursday."),
           (12, 1, "I would suggest Thursday, because the large room is free then."),
           (17, 2, "That sounds reasonable. I’ll add it to the minutes right away."),
           (22, 1, "Very good. Are there any other open points?"),
           (26, 2, "Yes, the budget for the second phase has to be settled by the end of October."),
           (32, 1, "I’ll send everyone an overview tomorrow."),
           (36, 2, "Thank you, then we’re done for today.")],
}


def sample(lang):
    """Erfundene Dateinamen und Zielordner"""
    names, folder = FILES.get(lang, FILES["en"])
    return names, folder.replace("D:\\", "/home/demo/") if LINUX else folder


def wait(ms=0):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def look(dark):
    """Festes Aussehen, unabhaengig von Design und Akzentfarbe dieses Rechners."""
    app = QApplication.instance()
    app.styleHints().setColorScheme(Qt.ColorScheme.Dark if dark else Qt.ColorScheme.Light)
    wait(50)
    pal = app.palette()
    pal.setColor(QPalette.ColorRole.Accent, QColor("#4cc2ff" if dark else "#0067c0"))
    pal.setColor(QPalette.ColorRole.Highlight, QColor("#0078d4"))
    app.setPalette(pal)
    wait(50)


def picture(widget) -> QPixmap:
    """Bild eines Fensters mit fester Aufloesung, unabhaengig von der Skalierung des Bildschirms."""
    pm = QPixmap(round(widget.width() * RATIO), round(widget.height() * RATIO))
    pm.setDevicePixelRatio(RATIO)
    pm.fill(widget.palette().window().color())
    widget.render(pm)
    return pm


def save(pm, *path):
    path = os.path.join(*path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pm.save(path)
    print(os.path.basename(path), pm.width(), "x", pm.height(), flush=True)


def over(base: QPixmap, dlg) -> QPixmap:
    """Dialog mit angedeuteter Titelleiste mittig ueber dem abgedunkelten Hauptfenster."""
    base, pm = QPixmap(base), picture(dlg)
    bar = 34.0
    k = min(1.0, (H - 30 - bar) / dlg.height())
    dw, dh = dlg.width() * k, dlg.height() * k
    x, y = (W - dw) / 2, (H - dh - bar) / 2
    p = QPainter(base)
    p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
    p.fillRect(QRectF(0, 0, W, H), QColor(0, 0, 0, 120))
    for i in range(12, 0, -2):
        shadow = QPainterPath()
        shadow.addRoundedRect(QRectF(x - i, y - i + 4, dw + 2 * i, dh + bar + 2 * i), 10 + i, 10 + i)
        p.fillPath(shadow, QColor(0, 0, 0, 12))
    frame = QPainterPath()
    frame.addRoundedRect(QRectF(x, y, dw, dh + bar), 9, 9)
    p.setClipPath(frame)
    p.fillRect(QRectF(x, y, dw, bar), QColor("#eef1f5"))
    p.setPen(QColor("#1f2328"))
    p.setFont(QApplication.font())
    side = Qt.AlignmentFlag.AlignRight if dlg.layoutDirection() == Qt.LayoutDirection.RightToLeft else Qt.AlignmentFlag.AlignLeft
    p.drawText(QRectF(x + 14, y, dw - 28, bar), side | Qt.AlignmentFlag.AlignVCenter, dlg.windowTitle())
    p.drawPixmap(QRectF(x, y + bar, dw, dh), pm, QRectF(pm.rect()))
    p.setClipping(False)
    p.setPen(QPen(QColor("#b9c0ca"), 1))
    p.drawPath(frame)
    p.end()
    return base


def demo_window(lang):
    """Hauptfenster nach einem Beispiel-Durchlauf; es wird nichts gerechnet."""
    from transkriptor import gpu, i18n, settings
    from transkriptor.app import MainWindow
    from transkriptor.runner import DONE, Entry

    names, folder = sample(lang)
    gpu.pack_installed = lambda: True
    cfg = settings.load()
    cfg.update({"model": "large-v3", "device": "auto", "diarize": True, "timestamps": True, "out_format": "both",
                "rec_language": "auto", "ui_language": lang, "out_dir": folder,
                "gpu_probe": {"ok": True, "key": gpu.probe_key(), "name": "NVIDIA GeForce RTX 3090"}})
    i18n.set_language(lang)
    win = MainWindow(cfg)
    win.change_language(lang)
    win.resize(W, H)
    win.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
    win.show()
    for i, n in enumerate(names):
        e = Entry(f"/home/demo/{n}" if LINUX else f"D:\\{n}", n, remote=(i == 3))
        e.status = DONE
        win.runner.entries.append(e)
    win.runner.list_changed.emit()
    wait(100)
    demo_log(win, lang, 5)
    win.set_status("st_done", {"ok": 5, "n": 5})
    win.progress.setValue(1000)
    win.btn_open.setEnabled(True)
    wait(300)
    return win


def demo_log(win, lang, files):
    """Protokoll mit erfundenen Zeiten; files = angefangene Dateien, die letzte laeuft noch (ausser alle 5)."""
    from transkriptor.app import resolve
    names, folder = sample(lang)
    spoken = f"lang_{lang if lang in TALK else 'en'}"
    clock = datetime.datetime(2026, 12, 22, 14, 30, 2)
    win.log_view.clear()

    def log(key, seconds=0, **args):
        nonlocal clock
        clock += datetime.timedelta(seconds=seconds)
        win.log_view.appendPlainText(f"{clock:%H:%M:%S}  {resolve(key, args)}")

    log("log_start", n=5, model="large-v3", device={"key": "log_device_gpu", "args": {"name": "NVIDIA GeForce RTX 3090"}})
    runs = (("00:42:18", 403, 6.3, 2), ("01:07:55", 641, 6.4, 2), ("01:28:03", 829, 6.4, 1), ("00:01:12", 16, 4.5, 1), ("00:55:40", 527, 6.3, 3))
    for i, (length, seconds, speed, speakers) in enumerate(runs[:files]):
        stem = os.path.splitext(names[i])[0]
        log("st_file", 1, i=i + 1, n=5, name=names[i])
        log("log_duration", 1, dur=length)
        log("log_lang", 1, lang={"key": spoken}, prob=100)
        if i + 1 == files < 5:
            break
        log("log_speakers", seconds - 3, n=speakers)
        log("log_saved", 1, path=f"{folder}{SEP}{stem}.txt")
        log("log_saved", 0, path=f"{folder}{SEP}{stem}.pdf")
        log("log_file_done", 0, time=f"00:{seconds // 60:02d}:{seconds % 60:02d}", speed=speed)
    bar = win.log_view.verticalScrollBar()
    bar.setValue(bar.maximum())


def show_running(win, lang):
    from transkriptor.runner import RUNNING, WAITING
    entries = win.runner.entries
    entries[1].status = RUNNING
    for e in entries[2:]:
        e.status = WAITING
    win.runner.list_changed.emit()
    demo_log(win, lang, 2)
    win.set_status("st_transcribing", {"pos": "00:31:40", "dur": "01:07:55"})
    win._set_running(True)
    win.progress.setValue(287)
    wait(200)


def run_language(out, lang):
    from transkriptor import engine, export, i18n
    from transkriptor.app import APP_DISPLAY_NAME, LanguageDialog, SettingsDialog
    from transkriptor.remote import netinfo
    from transkriptor.remote.store import Device
    from transkriptor.remote.system import system
    from transkriptor.remote_dialog import RemoteDialog

    out = os.path.join(out, lang)
    win = demo_window(lang)
    base = picture(win)
    save(base, out, "linux.png" if LINUX else "main.png")

    # Fernzugriff: erfundener Rechner, erfundene Adressen; der QR-Code fuehrt nirgendwohin
    netinfo.host_name = lambda: "Demo-PC"
    netinfo.addresses = lambda: {"lan": ["192.168.178.20"], "tailscale": ["100.101.102.103"]}
    system.firewall_name = lambda: "ufw" if LINUX else "Windows"
    system.firewall_rule_present = lambda port: True
    system.autostart_enabled = lambda: True
    win.cfg.update({"remote_enabled": True, "tray_on_close": True})
    shown, win.cfg["remote_port"] = win.cfg["remote_port"], 47999
    win.remote.apply_settings()
    win.remote.store._devices["demo"] = Device("demo", "Android", "", time.time() - 9e5, time.time() - 240, "tailscale")
    dlg = RemoteDialog(win)
    dlg.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
    dlg.show()
    wait(200)
    dlg._start_pairing()
    dlg._refresh_devices()
    dlg.spn_port.blockSignals(True)
    dlg.spn_port.setValue(shown)
    for label in dlg.findChildren(QLabel):
        label.setText(label.text().replace("47999", str(shown)))
    wait(200)
    dlg.chk_close.setEnabled(True)  # hier gibt es keinen Infobereich
    save(over(base, dlg), out, "linux-remote.png" if LINUX else "remote.png")
    win.remote.stop()
    dlg.close()
    if LINUX:
        return

    dlg = SettingsDialog(win)
    dlg.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
    dlg.show()
    dlg.resize(640, dlg.height())
    storage = {os.environ["TRANSKRIPTOR_DATA_DIR"]: rf"C:\Users\Demo\AppData\Local\{APP_DISPLAY_NAME}"}
    for expanded, name in ((False, "settings.png"), (True, "settings-languages.png")):
        dlg.lang_toggle.setChecked(expanded)
        wait(150)
        for label in dlg.findChildren(QLabel):
            for real, demo in storage.items():
                if real in label.text():
                    label.setText(label.text().replace(real, demo).replace("/", "\\"))
        dlg._fit()
        wait(150)
        save(over(base, dlg), out, name)
    dlg.close()

    dlg = LanguageDialog(lang)
    dlg.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
    dlg.show()
    wait(150)
    save(over(base, dlg), out, "first-start.png")
    dlg.close()

    look(dark=True)
    show_running(win, lang)
    save(picture(win), out, "running.png")

    spoken = lang if lang in TALK else "en"
    talk = TALK[spoken]
    lines = [engine.Line(s, (talk[i + 1][0] if i + 1 < len(talk) else s + 4), text, spk) for i, (s, spk, text) in enumerate(talk)]
    t = export.Transcript(FILES.get(lang, FILES["en"])[0][0], datetime.datetime(2026, 12, 22, 14, 30), spoken, "large-v3",
                          i18n.tr("log_device_gpu", name="NVIDIA GeForce RTX 3090"), 40.0, lines, 2, True)
    export.write_pdf(t, os.path.join(out, "transcript.pdf"), lang)


def pdf_excerpt(pdf, png):
    """Anfang der ersten Seite (ohne den leeren Rand oben) in der Groesse der uebrigen Bilder, mit duennem Rand."""
    w, h = round(W * RATIO), round(H * RATIO)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", "300", "-png", "-f", "1", "-l", "1", "-scale-to-x", str(w), "-scale-to-y", "-1", pdf,
                        os.path.join(tmp, "p")], check=True)
        page = QPixmap(os.path.join(tmp, sorted(os.listdir(tmp))[0])).copy(0, 200, w, h)
    p = QPainter(page)
    p.setPen(QPen(QColor("#b9c0ca"), 3))
    p.drawRect(1, 1, w - 3, h - 3)
    p.end()
    save(page, os.path.abspath(png))


if __name__ == "__main__":
    app = QApplication(sys.argv[:1])
    if LINUX:
        from PySide6.QtGui import QFont
        app.setFont(QFont("Noto Sans", 10))
        app.setStyle("Fusion")
        from transkriptor import linux
        linux.load_fonts()   # Ordner fonts eines gebauten Pakets: TRANSKRIPTOR_HOME=build/linux/stage
    look(dark=False)
    if sys.argv[1] == "--pdf":
        pdf_excerpt(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "--rtl":
        save(picture(demo_window("ar")), sys.argv[2], "shared", "main-ar.png")
    else:
        run_language(sys.argv[1], sys.argv[2])
    print("ok", flush=True)
    os._exit(0)
