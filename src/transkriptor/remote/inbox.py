"""Eingangsordner für Aufnahmen vom Handy.

Eine Übertragung wächst in ``<kennung>.part`` und lässt sich nach einem Verbindungsabbruch fortsetzen. Fertige
Dateien liegen je in einem eigenen Unterordner unter ihrem ursprünglichen Namen. ``index.json`` merkt sich, was noch
nicht verarbeitet ist, damit ein Neustart des Programms nichts verliert.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import shutil
import time
import uuid
from pathlib import Path

from .. import paths

log = logging.getLogger(__name__)

PART_DAYS = 3
_RESERVED = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))}


def folder() -> Path:
    return Path(paths.inbox_dir())


def safe_name(name: str) -> str:
    """Dateiname ohne Pfadteile und unter Windows verbotene Zeichen."""
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", str(name)).strip(" .")
    stem, ext = os.path.splitext(name)
    stem = stem.strip(" .")[:120] or "Aufnahme"
    return (f"_{stem}" if stem.lower() in _RESERVED else stem) + ext[:12]


def part_file(device_id: str, upload_id: str) -> Path:
    return folder() / (hashlib.sha256(f"{device_id}:{upload_id}".encode()).hexdigest()[:32] + ".part")


def finish(part: Path, name: str) -> Path:
    own = folder() / uuid.uuid4().hex[:12]
    own.mkdir()
    target = own / safe_name(name)
    part.replace(target)
    return target


def undo(target: Path, part: Path) -> None:
    try:
        target.replace(part)
        target.parent.rmdir()
    except OSError:
        discard(target)


def discard(path) -> None:
    """Löscht eine Aufnahme, aber nur innerhalb des Eingangsordners."""
    p, root = Path(path), folder()
    try:
        inside = p.resolve().is_relative_to(root.resolve()) and p.resolve() != root.resolve()
    except OSError:
        return
    if not inside:
        return
    if p.parent != root:
        shutil.rmtree(p.parent, ignore_errors=True)
    else:
        p.unlink(missing_ok=True)


def save_index(entries: list[dict]) -> None:
    tmp = folder() / "index.tmp"
    try:
        tmp.write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")
        tmp.replace(folder() / "index.json")
    except OSError:
        log.warning("Eingangsliste konnte nicht gespeichert werden")


def restore() -> list[dict]:
    """Unverarbeitete Aufnahmen der letzten Sitzung; alles andere im Ordner wird gelöscht."""
    root = folder()
    try:
        known = [e for e in json.loads((root / "index.json").read_text(encoding="utf-8")) if isinstance(e, dict)]
    except (OSError, ValueError):
        known = []
    keep = [e for e in known if (root / str(e.get("folder")) / str(e.get("file"))).is_file()]
    folders = {e["folder"] for e in keep}
    for p in root.iterdir():
        if p.is_dir() and p.name not in folders:
            shutil.rmtree(p, ignore_errors=True)
        elif p.suffix == ".part" and time.time() - p.stat().st_mtime > PART_DAYS * 86400:
            p.unlink(missing_ok=True)
    return [{**e, "path": str(root / e["folder"] / e["file"])} for e in keep]
