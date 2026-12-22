"""Persistente Einstellungen (JSON)."""

import json
import os
import tempfile

from . import EDITION, paths

DEFAULTS = {
    "ui_language": EDITION["default_language"],  # Standard bei Installation
    "rec_language": EDITION["default_recording_language"],  # auto|de|fr|en|lb
    "model": "large-v3",
    "device": "auto",             # auto|cuda|cpu
    "out_format": "both",         # txt|pdf|both
    "timestamps": True,
    "diarize": False,
    "num_speakers": 0,            # 0 = automatisch
    "out_dir": "",
    "gpu_probe": {},              # {"ok": bool, "name": str, "error": str, "key": str}
    "window_geometry": "",
    # Fernzugriff (Android-App), standardmaessig aus
    "remote_enabled": False,
    "remote_lan": True,
    "remote_tailscale": True,
    "remote_port": 47867,
    "remote_keep_awake": False,
    "tray_on_close": False,
}


def settings_path() -> str:
    return os.path.join(paths.config_dir(), "settings.json")


def load() -> dict:
    data = dict(DEFAULTS)
    try:
        with open(settings_path(), "r", encoding="utf-8") as fh:
            stored = json.load(fh)
        if isinstance(stored, dict):
            for key, value in stored.items():
                if key in DEFAULTS:
                    data[key] = value
    except (OSError, ValueError):
        pass
    return data


def save(data: dict) -> None:
    target = settings_path()
    clean = {k: data.get(k, v) for k, v in DEFAULTS.items()}
    fd, tmp = tempfile.mkstemp(prefix="settings-", suffix=".json", dir=os.path.dirname(target))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(clean, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, target)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
