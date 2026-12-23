"""Transkriptor – lokale Transkription von Audio- und Videodateien.

Namen und Vorgaben dieser Ausgabe stehen in EDITION. Eine lokale Datei ``edition.json`` neben diesem Modul
kann einzelne Werte ersetzen (eigene Ausgabe mit anderem Namen); sie gehoert nicht ins Repository.
"""
import json as _json
import os as _os

EDITION = {
    "name": "Transkriptor",                 # Anzeigename (Fenster, Startmenue, Infobereich)
    "folder": "Transkriptor",               # Programmordner
    "publisher": "MolNi1993",
    "app_id": "MolNi1993.Transkriptor",     # Windows-AppUserModelID (Taskleiste)
    "linux_app_id": "io.github.molni1993.Transkriptor",  # Name der .desktop-Datei und des Symbols unter Linux
    "data_dir": "Transkriptor",             # versionsunabhaengig: Modelle bleiben bei Updates erhalten
    "legacy_data_dirs": ["Transkriptor (W01 V2)"],  # Datenordner frueherer Versionen
    "default_language": "en",               # Oberflaechensprache beim ersten Start
    "default_recording_language": "auto",
    "ask_language": True,                   # beim ersten Start nach der Sprache fragen
    "remote_app": "Transkriptor Remote",    # Android-App
    "remote_app_url": "https://github.com/MolNi1993/Transkriptor-Remote/releases/latest",
    "firewall_rule": "Transkriptor Remote",  # Name der Regel in der Firewall
    "source_url": "https://github.com/MolNi1993/Transkriptor",
    # Installer (installer/build_windows.sh)
    "uninstall_key": "Transkriptor-MolNi1993",
    "installer_name": "Transkriptor-v{version}-Setup",
    "installer_languages": "multi",         # "multi" = nach der Windows-Sprache, "de" = nur Deutsch
    "uninstaller": "Uninstall.exe",
}
try:
    with open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "edition.json"), encoding="utf-8") as _fh:
        EDITION.update(_json.load(_fh))
except FileNotFoundError:
    pass

__version__ = "3.0.0"
APP_NAME = "Transkriptor"
APP_DISPLAY_NAME = EDITION["name"]
APP_USER_MODEL_ID = EDITION["app_id"]
PUBLISHER = EDITION["publisher"]
DATA_DIR_NAME = EDITION["data_dir"]
LEGACY_DATA_DIR_NAMES = tuple(EDITION["legacy_data_dirs"])
