"""Speicherorte von Einstellungen, Modellen und GPU-Bibliotheken.

Windows:  Einstellungen  %APPDATA%\\Transkriptor (W01 V2)\\settings.json
          Daten          %LOCALAPPDATA%\\Transkriptor (W01 V2)\\  (models, gpu, jobs)
Andere:   ~/.config/transkriptor-w01v2  bzw.  ~/.local/share/transkriptor-w01v2

Fuer Tests lassen sich beide Orte ueber TRANSKRIPTOR_CONFIG_DIR und
TRANSKRIPTOR_DATA_DIR umlenken.
"""

import os
import sys

from . import APP_FOLDER_NAME

IS_WINDOWS = sys.platform == "win32"


def _ensure(path: str) -> str:
    os.makedirs(path, exist_ok=True)
    return path


def config_dir() -> str:
    override = os.environ.get("TRANSKRIPTOR_CONFIG_DIR")
    if override:
        return _ensure(override)
    if IS_WINDOWS:
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        return _ensure(os.path.join(base, APP_FOLDER_NAME))
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return _ensure(os.path.join(base, "transkriptor-w01v2"))


def data_dir() -> str:
    override = os.environ.get("TRANSKRIPTOR_DATA_DIR")
    if override:
        return _ensure(override)
    if IS_WINDOWS:
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return _ensure(os.path.join(base, APP_FOLDER_NAME))
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return _ensure(os.path.join(base, "transkriptor-w01v2"))


def models_dir() -> str:
    return _ensure(os.path.join(data_dir(), "models"))


def gpu_dir() -> str:
    return os.path.join(data_dir(), "gpu")


def jobs_dir() -> str:
    return _ensure(os.path.join(data_dir(), "jobs"))


def package_dir() -> str:
    return os.path.dirname(os.path.abspath(__file__))


def assets_dir() -> str:
    return os.path.join(package_dir(), "assets")


def install_root() -> str:
    """Installationsordner (INSTDIR) bzw. Projektordner beim Start aus dem Quellcode."""
    home = os.environ.get("TRANSKRIPTOR_HOME")
    if home:
        return home
    # <root>/app/transkriptor  oder  <root>/src/transkriptor
    return os.path.dirname(os.path.dirname(package_dir()))


def diarization_model_dirs() -> list:
    """Moegliche Orte der Sprechererkennungs-Modelle (mitgeliefert, dann heruntergeladen)."""
    dirs = []
    override = os.environ.get("TRANSKRIPTOR_DIAR_DIR")
    if override:
        dirs.append(override)
    dirs.append(os.path.join(install_root(), "models", "diarization"))
    dirs.append(os.path.join(data_dir(), "diarization"))
    return dirs


def python_for_subprocess() -> str:
    """Python-Interpreter fuer Arbeits- und Pruefprozesse (ohne Konsolenfenster)."""
    for var in ("TRANSKRIPTOR_PYTHONW", "TRANSKRIPTOR_PYTHON"):
        exe = os.environ.get(var)
        if exe and os.path.exists(exe):
            return exe
    exe = sys.executable
    if IS_WINDOWS and exe.lower().endswith("python.exe"):
        candidate = exe[:-10] + "pythonw.exe"
        if os.path.exists(candidate):
            return candidate
    return exe


def source_root_for_pythonpath() -> str:
    """Ordner, der das Paket 'transkriptor' enthaelt (fuer PYTHONPATH im Quellcode-Betrieb)."""
    return os.path.dirname(package_dir())
