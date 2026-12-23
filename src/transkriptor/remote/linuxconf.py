"""Linux-Funktionen für den Fernzugriff: Firewall (ufw, firewalld), Autostart, Wachhalten.

Gleiche Schnittstelle wie ``winconf``. Der Zustand der Firewall lässt sich ohne Administratorrechte nicht lesen;
gemerkt wird deshalb, für welchen Port die Freigabe zuletzt gelungen ist (``remote/firewall.json``).
"""
from __future__ import annotations

import json
import logging
import os
import shutil
import subprocess

from .. import EDITION, linux, paths
from .netinfo import LAN_NETS, TAILSCALE_NET

log = logging.getLogger(__name__)

GROUP_TITLE = "Linux"
TAILSCALE_URL = "https://tailscale.com/download/linux"
RULE_NAME = EDITION["firewall_rule"]
AUTOSTART = True
SOURCES = [str(n) for n in (*LAN_NETS, TAILSCALE_NET)]  # eigenes Netz und Tailscale, nicht das Internet

_pending: tuple[subprocess.Popen, str, int] | None = None


# ------------------------------------------------------------ Firewall
def _service_active(name: str) -> bool:
    try:
        return subprocess.run(["systemctl", "is-active", "--quiet", name], timeout=5, stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _ufw_enabled() -> bool:
    try:
        with open("/etc/ufw/ufw.conf", encoding="utf-8") as fh:
            return any(line.strip().lower() == "enabled=yes" for line in fh)
    except OSError:
        return False


def firewall_name() -> str:
    """Name der aktiven Firewall oder "" (keine gefunden)."""
    if _service_active("firewalld"):
        return "firewalld"
    return "ufw" if _ufw_enabled() else ""


def _state_file() -> str:
    return os.path.join(paths.remote_dir(), "firewall.json")


def _opened() -> dict:
    try:
        with open(_state_file(), encoding="utf-8") as fh:
            data = json.load(fh)
        return {k: int(v) for k, v in data.items()} if isinstance(data, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def firewall_rule_present(port: int) -> bool | None:
    """True/False, ob die Freigabe für diesen Port eingerichtet wurde (None = keine aktive Firewall)."""
    name = firewall_name()
    return _opened().get(name) == port if name else None


def firewall_commands(name: str, port: int, old: int | None = None) -> str:
    """Befehle für die Freigabe; eine frühere Freigabe für einen anderen Port wird entfernt."""
    port, out = int(port), []
    if name == "ufw":
        if old and old != port:
            out += [f"ufw delete allow proto tcp from {net} to any port {int(old)} || true" for net in SOURCES]
        out += [f"ufw allow proto tcp from {net} to any port {port} comment '{RULE_NAME}'" for net in SOURCES]
        return "set -e\n" + "\n".join(out)

    def rule(net: str, number: int) -> str:
        return f"""'rule family="ipv4" source address="{net}" port port="{number}" protocol="tcp" accept'"""

    for scope in ("", "--permanent "):  # sofort und dauerhaft; ein Neuladen würde fremde Laufzeitregeln verwerfen
        if old and old != port:
            out += [f"firewall-cmd -q {scope}--remove-rich-rule={rule(net, int(old))} || true" for net in SOURCES]
        out += [f"firewall-cmd -q {scope}--add-rich-rule={rule(net, port)}" for net in SOURCES]
    return "set -e\n" + "\n".join(out)


def can_open_firewall() -> bool:
    return shutil.which("pkexec") is not None


def open_firewall(port: int) -> bool:
    """Startet die Einrichtung mit Administratorrechten (das System fragt nach dem Passwort)."""
    global _pending
    name = firewall_name()
    if not name or not can_open_firewall() or firewall_pending():
        return False
    try:
        proc = subprocess.Popen(["pkexec", "/bin/sh", "-c", firewall_commands(name, port, _opened().get(name))],
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        return False
    _pending = (proc, name, int(port))
    log.info("Firewall-Einrichtung gestartet (%s)", name)
    return True


def firewall_pending() -> bool:
    """True, solange die Passwortabfrage offen ist; danach wird das Ergebnis gemerkt."""
    global _pending
    if _pending is None:
        return False
    proc, name, port = _pending
    code = proc.poll()
    if code is None:
        return True
    _pending = None
    if code == 0:
        try:
            linux.write_file(_state_file(), json.dumps({**_opened(), name: port}).encode())
        except OSError:
            log.warning("Freigabe der Firewall konnte nicht gemerkt werden")
    log.info("Firewall-Einrichtung beendet (Code %s)", code)
    return False


# ------------------------------------------------------------ Autostart
def _autostart_file() -> str:
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "autostart", linux.DESKTOP_ID + ".desktop")


def autostart_enabled() -> bool:
    """Berücksichtigt auch, wenn die Einstellungen der Arbeitsumgebung den Eintrag abgeschaltet haben."""
    try:
        with open(_autostart_file(), encoding="utf-8") as fh:
            lines = {line.strip().lower() for line in fh}
    except OSError:
        return False
    return not lines & {"hidden=true", "x-gnome-autostart-enabled=false"}


def set_autostart(on: bool) -> None:
    if on:
        linux.write_file(_autostart_file(), linux.desktop_entry("--tray", menu=False).encode("utf-8"))
    else:
        try:
            os.remove(_autostart_file())
        except FileNotFoundError:
            pass
    log.info("Autostart %s", "eingeschaltet" if on else "ausgeschaltet")


# ------------------------------------------------------------ Wachhalten
_inhibitor: subprocess.Popen | None = None


def keep_awake(on: bool) -> None:
    """Verhindert den Bereitschaftsmodus über systemd-logind (der Bildschirm darf ausgehen).

    Die Sperre hält ein Hilfsprozess, der auf seine Standardeingabe wartet: Endet das Programm, auf welche Weise auch
    immer, schließt das System die Leitung, und die Sperre ist aufgehoben.
    """
    global _inhibitor
    if on == (_inhibitor is not None and _inhibitor.poll() is None):
        return
    if not on:
        proc, _inhibitor = _inhibitor, None
        proc.stdin.close()
        try:
            proc.wait(3)
        except subprocess.TimeoutExpired:
            proc.kill()
        log.info("Bereitschaftsmodus wieder erlaubt")
        return
    tool = shutil.which("systemd-inhibit") or shutil.which("elogind-inhibit")
    if not tool:
        log.warning("systemd-inhibit fehlt: Bereitschaftsmodus wird nicht verhindert")
        return
    try:
        _inhibitor = subprocess.Popen([tool, "--what=sleep", "--mode=block", f"--who={EDITION['name']}",
                                       "--why=Remote access is active", "cat"],
                                      stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        return
    log.info("Bereitschaftsmodus verhindert")
