"""Ausgabe als Text (.txt) und PDF (.pdf).

Die PDF-Ausgabe nutzt Qt (QTextDocument + QPdfWriter). Dadurch werden alle
Schriften der 11 Oberflaechensprachen inkl. Arabisch/Urdu (rechts nach links)
und Hindi/Bengali korrekt gesetzt; die Schriften werden eingebettet.
"""

import datetime as _dt
import html
import os
import sys
from dataclasses import dataclass
from typing import List, Optional

from . import APP_DISPLAY_NAME
from .engine import Line, fmt_ts
from .i18n import font_families, recording_language_name, tr

PARAGRAPH_PAUSE = 2.0  # Sekunden Pause, ab der ein neuer Absatz beginnt


@dataclass
class Transcript:
    source_name: str
    created: _dt.datetime
    language: str
    model: str
    device_label: str
    duration: float
    lines: List[Line]
    speakers: Optional[int]   # Anzahl erkannter Sprecher oder None
    timestamps: bool


def _speaker(n: int, lang: str) -> str:
    return tr("out_speaker", lang, n=n)


def body_paragraphs(t: Transcript, lang: str):
    """Absaetze als Listen von (zeitstempel|None, sprecher|None, text)."""
    paragraphs, current = [], []
    with_spk = t.speakers is not None
    prev = None
    for ln in t.lines:
        ts = fmt_ts(ln.start) if t.timestamps else None
        spk = _speaker(ln.speaker, lang) if with_spk and ln.speaker else None
        if prev is not None:
            new_par = (with_spk and ln.speaker != prev.speaker) or \
                      (not with_spk and ln.start - prev.end >= PARAGRAPH_PAUSE)
            if new_par and current:
                paragraphs.append(current)
                current = []
        if t.timestamps:
            current.append((ts, spk, ln.text))
        elif current:
            # ohne Zeitstempel: fortlaufender Text je Absatz
            current[-1] = (None, current[-1][1], current[-1][2] + " " + ln.text)
        else:
            current.append((None, spk, ln.text))
        prev = ln
    if current:
        paragraphs.append(current)
    return paragraphs


def header_lines(t: Transcript, lang: str):
    colon = tr("colon", lang)
    lang_label = recording_language_name(t.language, lang)
    lang_value = f"{lang_label} ({t.language})" if lang_label != t.language else t.language
    rows = [
        (tr("out_created", lang), t.created.strftime("%Y-%m-%d %H:%M")),
        (tr("out_language", lang), lang_value),
        (tr("out_model", lang), f"{t.model} · {t.device_label}"),
        (tr("out_duration", lang), fmt_ts(t.duration)),
    ]
    if t.speakers is not None:
        rows.append((tr("out_speakers", lang), str(t.speakers)))
    title = f"{tr('out_title', lang)}{colon}{t.source_name}"
    return title, [(k, v, colon) for k, v in rows]


def unique_path(folder: str, stem: str, ext: str) -> str:
    """Vorhandene Dateien werden nie ueberschrieben: 'Name (2).txt' usw."""
    candidate = os.path.join(folder, stem + ext)
    n = 2
    while os.path.exists(candidate):
        candidate = os.path.join(folder, f"{stem} ({n}){ext}")
        n += 1
    return candidate


def write_txt(t: Transcript, path: str, lang: str) -> str:
    title, rows = header_lines(t, lang)
    out = [title]
    out += [f"{k}{colon}{v}" for k, v, colon in rows]
    out.append("")
    colon = tr("colon", lang)
    for par in body_paragraphs(t, lang):
        for ts, spk, text in par:
            prefix = f"[{ts}] " if ts else ""
            if spk:
                prefix += f"{spk}{colon}"
            out.append(prefix + text)
        out.append("")
    tmp = path + ".part"
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write("\r\n".join(out) if sys.platform == "win32" else "\n".join(out))
    os.replace(tmp, path)
    return path


# --------------------------------------------------------------------------- PDF
_qt_app = None


def _ensure_qt():
    global _qt_app
    from PySide6.QtGui import QGuiApplication
    app = QGuiApplication.instance()
    if app is None:
        if sys.platform != "win32":  # der Arbeitsprozess braucht keine Verbindung zum Bildschirm
            os.environ["QT_QPA_PLATFORM"] = "offscreen"
        _qt_app = QGuiApplication(["transkriptor"])
        app = _qt_app
        if sys.platform != "win32":
            from . import linux
            linux.load_fonts()
    return app


def _font_family(lang: str) -> str:
    from PySide6.QtGui import QFontDatabase
    families = set(QFontDatabase.families())
    # Nirmala UI (Hindi, Bengali) ist eine Schriftsammlung, aus der Qt immer den fetten Schnitt einbettet: dort bleibt Segoe UI
    own = font_families(lang) if lang == "zh" else []
    for name in (*own, "Segoe UI", "Noto Sans", "DejaVu Sans", "Arial"):
        if name in families:
            return name
    return ""


def build_html(t: Transcript, lang: str) -> str:
    esc = html.escape
    title, rows = header_lines(t, lang)
    colon = tr("colon", lang)
    parts = [f'<p style="font-size:15pt; font-weight:600; margin:0 0 6px 0;">{esc(title)}</p>']
    for k, v, c in rows:
        parts.append(f'<p style="font-size:9pt; color:#555555; margin:0;">{esc(k)}{esc(c)}{esc(v)}</p>')
    parts.append('<hr style="background-color:#555555;"/>')   # sonst im dunklen Windows-Design unsichtbar
    for par in body_paragraphs(t, lang):
        lines = []
        for ts, spk, text in par:
            seg = ""
            if ts:
                seg += f'<span style="color:#777777;">[{esc(ts)}]</span> '
            if spk:
                seg += f'<b>{esc(spk)}{esc(colon)}</b>'
            seg += esc(text)
            lines.append(f'<p style="margin:0 0 2px 0;">{seg}</p>')
        parts.append('<div style="margin:0 0 10px 0;">' + "".join(lines) + "</div>")
    return "<html><body>" + "".join(parts) + "</body></html>"


def write_pdf(t: Transcript, path: str, lang: str) -> str:
    _ensure_qt()
    from PySide6.QtCore import QMarginsF
    from PySide6.QtGui import QFont, QPageLayout, QPageSize, QPdfWriter, QTextDocument

    tmp = path + ".part"
    writer = QPdfWriter(tmp)
    writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    writer.setPageMargins(QMarginsF(18, 18, 18, 18), QPageLayout.Unit.Millimeter)
    writer.setResolution(300)
    writer.setTitle(header_lines(t, lang)[0])
    writer.setCreator(APP_DISPLAY_NAME)

    doc = QTextDocument()
    family = _font_family(lang)
    font = QFont(family, 10) if family else QFont()
    font.setPointSize(10)
    try:  # keine Ligaturen: kopierter Text enthaelt "fi" statt "ﬁ"
        font.setFeature(QFont.Tag("liga"), 0)
        font.setFeature(QFont.Tag("clig"), 0)
    except Exception:
        pass
    doc.setDefaultFont(font)
    doc.setHtml(build_html(t, lang))
    doc.print_(writer)
    del writer  # Datei schliessen
    os.replace(tmp, path)
    return path
