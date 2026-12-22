"""Automatischer Oberflaechentest (ohne Bildschirm, QT_QPA_PLATFORM=offscreen).

Prueft: Sprachauswahl beim ersten Start, eingeklappte Sprachliste, Live-Umschaltung aller
11 Sprachen inkl. Rechts-nach-links, Speicherung der Wahl, und einen echten
Transkriptionslauf ueber den Arbeitsprozess.

Aufruf:  python tools/gui_smoke_test.py <medienordner> [modell]
"""

import json
import os
import sys
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
tmp = tempfile.mkdtemp(prefix="transkriptor-guitest-")
os.environ.setdefault("TRANSKRIPTOR_CONFIG_DIR", os.path.join(tmp, "cfg"))
os.environ.setdefault("TRANSKRIPTOR_DATA_DIR", os.path.join(tmp, "data"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from PySide6.QtCore import QEventLoop, Qt, QTimer  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QApplication, QComboBox, QGroupBox, QLabel  # noqa: E402

from transkriptor import EDITION, i18n, settings  # noqa: E402
from transkriptor.app import LanguageDialog, MainWindow  # noqa: E402

results = []


def visible_texts(*widgets):
    texts = []
    for root in widgets:
        texts.append(root.windowTitle())
        for w in root.findChildren(QLabel) + root.findChildren(QAbstractButton):
            texts.append(w.text())
        for g in root.findChildren(QGroupBox):
            texts.append(g.title())
        for c in root.findChildren(QComboBox):
            texts += [c.itemText(i) for i in range(c.count())]
    return texts


def check(name, cond):
    results.append((name, bool(cond)))
    print(("OK   " if cond else "FAIL ") + name)


def main():
    media = sys.argv[1]
    model = sys.argv[2] if len(sys.argv) > 2 else "tiny"
    app = QApplication(sys.argv[:1])
    cfg = settings.load()
    default = EDITION["default_language"]
    check("Erststart: vorgewaehlte Sprache", cfg["ui_language"] == default)
    first = LanguageDialog(default)
    first.show()
    app.processEvents()
    check("Erststart: 11 Sprachen, Vorwahl oben", first.list.count() == 11 and first.code() == default)
    seen = []
    for row in range(first.list.count()):
        first.list.setCurrentRow(row)
        code = first.code()
        seen.append(first.title.text() == i18n.tr("first_title", code) and first.button.text() == i18n.tr("first_next", code)
                    and (first.layoutDirection() == Qt.LayoutDirection.RightToLeft) == i18n.is_rtl(code))
    check("Erststart: Texte folgen der Markierung", all(seen))
    first.close()
    i18n.set_language(cfg["ui_language"])
    win = MainWindow(cfg)
    win.show()
    check("Fenstertitel", win.windowTitle() == EDITION["name"])
    check("Startknopf in der vorgewaehlten Sprache", win.btn_start.text() == i18n.tr("btn_start", default))

    win.open_settings()
    dlg = win.settings_dialog
    check("Sprachliste standardmaessig eingeklappt", not dlg.lang_body.isVisible())
    check("11 Sprachen in der Liste", len(dlg.lang_buttons) == 11)
    dlg.lang_toggle.setChecked(True)
    check("Sprachliste ausklappbar", dlg.lang_body.isVisible())
    dlg.lang_toggle.setChecked(False)

    for code in i18n.available_codes():
        dlg.lang_buttons[code].click()
        app.processEvents()
        ok = win.btn_start.text() == i18n.tr("btn_start", code) and \
            dlg.windowTitle().startswith(i18n.tr("settings_title", code))
        rtl = QApplication.layoutDirection() == Qt.LayoutDirection.RightToLeft
        check(f"Sprache {code}: Texte umgestellt", ok)
        leftovers = [t for t in visible_texts(win, dlg) if "{" in t or "}" in t]
        check(f"Sprache {code}: keine offenen Platzhalter {leftovers[:2]}", not leftovers)
        check(f"Sprache {code}: Kopfzeile der Sprachliste",
              dlg.lang_toggle.text() == i18n.tr("set_ui_lang_current", code, lang=i18n.native_name(code)))
        check(f"Sprache {code}: Leserichtung {'RTL' if code in ('ar', 'ur') else 'LTR'}",
              rtl == (code in ("ar", "ur")))
        stored = json.load(open(settings.settings_path(), encoding="utf-8"))["ui_language"]
        check(f"Sprache {code}: gespeichert", stored == code)
    dlg.lang_buttons["de"].click()
    app.processEvents()

    # Luxemburgisch waehlt das ZLS-Modell
    win.cmb_lang.setCurrentIndex(win.cmb_lang.findData("lb"))
    check("LB waehlt ZLS-Modell", win.cmb_model.currentData() == "lb-zls")
    win.cmb_lang.setCurrentIndex(win.cmb_lang.findData("de"))
    check("DE waehlt wieder large-v3", win.cmb_model.currentData() == "large-v3")

    # Echter Lauf
    files = [os.path.join(media, n) for n in ("dialog_de.mp3", "video_ohne_ton.mp4", "notiz.txt")]
    win.add_paths(files)
    check("nicht unterstuetzte Datei uebersprungen", win.lst.count() == 2)
    win.cmb_model.setCurrentIndex(win.cmb_model.findData(model))
    win.cmb_device.setCurrentIndex(win.cmb_device.findData("cpu"))
    win.chk_diar.setChecked(True)
    out = os.path.join(tmp, "out")
    win.ed_out.setText(out)

    import transkriptor.app as appmod
    appmod.message = lambda *a, **k: "ok"  # Meldungsfenster im Test nicht anzeigen
    win.start()
    loop = QEventLoop()
    timer = QTimer()
    timer.timeout.connect(lambda: (not win.is_running()) and loop.quit())
    timer.start(200)
    deadline = QTimer()
    deadline.setSingleShot(True)
    deadline.timeout.connect(loop.quit)
    deadline.start(20 * 60 * 1000)
    loop.exec()
    timer.stop()
    log = win.log_view.toPlainText()
    print(log)
    check("Lauf beendet", not win.is_running())
    check("TXT erzeugt", os.path.exists(os.path.join(out, "dialog_de.txt")))
    check("PDF erzeugt", os.path.exists(os.path.join(out, "dialog_de.pdf")))
    check("Datei ohne Ton gemeldet", "keine lesbare Tonspur" in log)
    check("Protokoll ohne offene Platzhalter", "{" not in log)
    check("Erkannte Sprache im Protokoll", "Erkannte Sprache: Deutsch" in log)
    check("Fortschritt 100 %", win.progress.value() == 1000)
    check("Zielordner-Knopf aktiv", win.btn_open.isEnabled())
    win.close()
    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} Pruefungen bestanden")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
