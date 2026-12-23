"""Wählt die Systemfunktionen für den Fernzugriff: ``winconf`` unter Windows, sonst ``linuxconf``."""
import sys

if sys.platform == "win32":
    from . import winconf as system
else:
    from . import linuxconf as system

__all__ = ["system"]
