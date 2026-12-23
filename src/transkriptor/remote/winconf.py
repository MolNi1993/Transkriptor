"""Windows-Funktionen für den Fernzugriff: Firewall-Regel, Autostart, Wachhalten."""
from __future__ import annotations

import logging
import subprocess
import sys

from .. import EDITION, paths

log = logging.getLogger(__name__)

RULE_NAME = EDITION["firewall_rule"]
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE = EDITION["data_dir"]
IS_WIN = sys.platform == "win32"
GROUP_TITLE = "Windows"
TAILSCALE_URL = "https://tailscale.com/download/windows"
AUTOSTART = IS_WIN


def firewall_name() -> str:
    return "Windows"


def can_open_firewall() -> bool:
    return IS_WIN


def firewall_pending() -> bool:
    return False


def firewall_rule_present(port: int = 0) -> bool | None:
    """True/False, ob die Regel für genau dieses Programm existiert (None = nicht feststellbar).

    Die Regel gilt für das Programm, nicht für einen Port (anders als unter Linux).
    """
    if not IS_WIN:
        return None
    try:
        res = subprocess.run(
            ["netsh", "advfirewall", "firewall", "show", "rule", f"name={RULE_NAME}", "verbose"],
            capture_output=True, timeout=20, creationflags=0x08000000,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if res.returncode != 0:
        return False
    # Ausgabe in der OEM-Codepage; Pfad mit Umlauten daher in mehreren Kodierungen suchen
    exe = paths.program_exe().lower()
    for enc in ("oem", "utf-8", "mbcs"):
        try:
            txt = res.stdout.decode(enc, "replace").lower()
        except LookupError:
            continue
        if exe in txt or exe in "".join(ln.strip() for ln in txt.splitlines()):
            return True
    return False


def firewall_commands(exe: str) -> str:
    """Befehlszeile für cmd /c: alte Regeln dieses Programms entfernen, neue anlegen.

    Erlaubt nur das eigene Netz und Tailscale (100.64.0.0/10), nicht das Internet.
    """
    n = "netsh advfirewall firewall"
    return (
        f'{n} delete rule name="{RULE_NAME}" & '
        f'{n} delete rule name=all dir=in program="{exe}" & '
        f'{n} add rule name="{RULE_NAME}" dir=in action=allow protocol=TCP program="{exe}" '
        f'remoteip=LocalSubnet,100.64.0.0/10 profile=any'
    )


def open_firewall(port: int = 0) -> bool:
    """Startet die Einrichtung mit Administratorrechten (Windows fragt nach). False = abgebrochen."""
    if not IS_WIN:
        return False
    import ctypes

    args = f'/c "{firewall_commands(paths.program_exe())}"'
    rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", args, None, 0)
    log.info("Firewall-Einrichtung gestartet (Code %s)", rc)
    return int(rc) > 32


def autostart_command() -> str:
    exe = paths.program_exe()
    return f'"{exe}" --tray' if exe != sys.executable else f'"{exe}" -m transkriptor --tray'


def autostart_enabled() -> bool:
    if not IS_WIN:
        return False
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            return bool(winreg.QueryValueEx(k, RUN_VALUE)[0])
    except OSError:
        return False


def set_autostart(on: bool) -> None:
    if not IS_WIN:
        return
    import winreg

    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
        if on:
            winreg.SetValueEx(k, RUN_VALUE, 0, winreg.REG_SZ, autostart_command())
        else:
            try:
                winreg.DeleteValue(k, RUN_VALUE)
            except FileNotFoundError:
                pass
    log.info("Autostart %s", "eingeschaltet" if on else "ausgeschaltet")


_awake = False


def keep_awake(on: bool) -> None:
    """Verhindert den Energiesparmodus (Bildschirm darf ausgehen). Immer aus demselben Thread aufrufen."""
    global _awake
    if not IS_WIN or on == _awake:
        return
    import ctypes

    es_continuous, es_system_required = 0x80000000, 0x00000001
    ctypes.windll.kernel32.SetThreadExecutionState(es_continuous | (es_system_required if on else 0))
    _awake = on
    log.info("Energiesparmodus %s", "verhindert" if on else "wieder erlaubt")
