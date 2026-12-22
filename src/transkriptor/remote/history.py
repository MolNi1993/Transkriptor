"""Liste der fertigen Transkripte für die Android-App (nur solange der Fernzugriff eingeschaltet ist)."""
from __future__ import annotations

import hashlib
import json
import logging
import os
import threading
import time
from pathlib import Path

log = logging.getLogger(__name__)

MAX_ENTRIES = 300


def file_key(path: str) -> str:
    return hashlib.sha256(str(path).encode("utf-8", "surrogatepass")).hexdigest()[:32]


class History:
    def __init__(self, path: Path):
        self.path = path
        self._lock = threading.Lock()
        self._items: list[dict] = []
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            self._items = [d for d in data if isinstance(d, dict) and isinstance(d.get("outputs"), list)]
        except (OSError, ValueError):
            pass

    def add(self, name: str, outputs: list[str], duration: float, language: str, speakers: int) -> None:
        with self._lock:
            self._items = [{"name": name, "outputs": [str(o) for o in outputs], "duration": round(duration),
                            "language": language, "speakers": speakers, "created": int(time.time())}, *self._items][:MAX_ENTRIES]
            tmp = self.path.with_suffix(".tmp")
            try:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                tmp.write_text(json.dumps(self._items, ensure_ascii=False), encoding="utf-8")
                tmp.replace(self.path)
            except OSError:
                log.warning("Transkriptliste konnte nicht gespeichert werden")

    def transcripts(self) -> list[dict]:
        """Einträge, von denen mindestens eine Datei noch da ist."""
        with self._lock:
            items = list(self._items)
        out = []
        for it in items:
            files = []
            for p in it["outputs"]:
                try:
                    files.append({"key": file_key(p), "name": os.path.basename(p), "size": os.path.getsize(p)})
                except OSError:
                    continue
            if files:
                out.append({**{k: it.get(k) for k in ("name", "duration", "language", "speakers", "created")},
                            "key": files[0]["key"], "files": files})
        return out

    def find(self, key: str) -> Path | None:
        with self._lock:
            for it in self._items:
                for p in it["outputs"]:
                    if file_key(p) == key:
                        return Path(p)
        return None
