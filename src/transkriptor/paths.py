"""Speicherorte von Einstellungen, Modellen und GPU-Bibliotheken.

Windows:  Einstellungen  %APPDATA%\\<Datenordner>\\settings.json
          Daten          %LOCALAPPDATA%\\<Datenordner>\\  (models, gpu, jobs, inbox, remote)
Linux:    Einstellungen  ~/.config/transkriptor/settings.json      (oder $XDG_CONFIG_HOME)
          Daten          ~/.local/share/transkriptor/              (oder $XDG_DATA_HOME)

Der Datenordner heisst in jeder Version gleich (EDITION["data_dir"]); Ordner frueherer
Versionen uebernimmt migrate_legacy() beim ersten Start.

Fuer Tests lassen sich beide Orte ueber TRANSKRIPTOR_CONFIG_DIR und
TRANSKRIPTOR_DATA_DIR umlenken.
"""

import os
import sys

from . import DATA_DIR_NAME, LEGACY_DATA_DIR_NAMES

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
        return _ensure(os.path.join(base, DATA_DIR_NAME))
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return _ensure(os.path.join(base, "transkriptor"))


def data_dir() -> str:
    override = os.environ.get("TRANSKRIPTOR_DATA_DIR")
    if override:
        return _ensure(override)
    if IS_WINDOWS:
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return _ensure(os.path.join(base, DATA_DIR_NAME))
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return _ensure(os.path.join(base, "transkriptor"))


def migrate_legacy() -> list:
    """Uebernimmt Einstellungen und Modelle einer frueheren Version (Umbenennen, kein Kopieren)."""
    moved = []
    if not IS_WINDOWS or os.environ.get("TRANSKRIPTOR_DATA_DIR"):
        return moved
    for var in ("APPDATA", "LOCALAPPDATA"):
        base = os.environ.get(var)
        if not base or os.path.exists(os.path.join(base, DATA_DIR_NAME)):
            continue
        for old in LEGACY_DATA_DIR_NAMES:
            source = os.path.join(base, old)
            if os.path.isdir(source):
                try:
                    os.rename(source, os.path.join(base, DATA_DIR_NAME))
                    moved.append(source)
                except OSError:
                    pass  # noch in Benutzung: alte Daten bleiben, wo sie sind
                break
    return moved


def models_dir() -> str:
    return _ensure(os.path.join(data_dir(), "models"))


def gpu_dir() -> str:
    return os.path.join(data_dir(), "gpu")


def jobs_dir() -> str:
    return _ensure(os.path.join(data_dir(), "jobs"))


def remote_dir() -> str:
    return _ensure(os.path.join(data_dir(), "remote"))


def inbox_dir() -> str:
    """Vom Handy gesendete Aufnahmen."""
    return _ensure(os.path.join(data_dir(), "inbox"))


def default_output_dir() -> str:
    """Zielordner fuer Aufnahmen vom Handy, wenn keiner eingestellt ist: Dokumente\\Transkriptor."""
    from PySide6.QtCore import QStandardPaths
    base = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DocumentsLocation) or os.path.expanduser("~")
    return os.path.join(base, "Transkriptor")


def program_exe() -> str:
    """Transkriptor.exe der Installation, sonst der laufende Python-Interpreter."""
    exe = os.path.join(os.environ.get("TRANSKRIPTOR_HOME") or "", "Transkriptor.exe")
    return exe if os.path.isfile(exe) else sys.executable


def appimage() -> str:
    """Linux: Pfad der AppImage-Datei, aus der dieses Programm laeuft, sonst ""."""
    file, mount = os.environ.get("APPIMAGE"), os.environ.get("APPDIR")
    # beide Variablen erben auch Programme, die aus einem fremden AppImage heraus gestartet werden
    inside = bool(mount) and os.path.realpath(package_dir()).startswith(os.path.realpath(mount) + os.sep)
    return file if file and inside and os.path.isfile(file) else ""


def program_command() -> list:
    """Linux: Befehl, mit dem sich das Programm neu starten laesst (Autostart, Startmenue)."""
    if appimage():
        return [appimage()]
    for name in ("transkriptor", "start.sh"):   # installiertes Paket bzw. Quellcode
        starter = os.path.join(install_root(), name)
        if os.path.isfile(starter):
            return [starter]
    return [sys.executable, "-m", "transkriptor"]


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


def python_flags() -> list:
    """Schalter fuer Arbeits- und Pruefprozesse. Die Linux-Pakete schirmen ihr Python von PYTHON*-Variablen ab."""
    return ["-I", "-X", "utf8"] if not IS_WINDOWS and os.environ.get("TRANSKRIPTOR_PYTHON") else ["-X", "utf8"]


def source_root_for_pythonpath() -> str:
    """Ordner, der das Paket 'transkriptor' enthaelt (fuer PYTHONPATH im Quellcode-Betrieb)."""
    return os.path.dirname(package_dir())
