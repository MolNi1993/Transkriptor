"""Startet das echte Hauptfenster (ohne Bildschirm) mit Fernzugriff auf 127.0.0.1 – Gegenstelle für Tests der Android-App.

Aufruf: python tools/remote_demo.py <ordner> [sekunden je Datei] [port]
Mit TRANSKRIPTOR_REAL=1 arbeitet der echte Arbeitsprozess statt der Attrappe.
Befehle über die Standardeingabe: pair (gibt den Inhalt eines neuen QR-Codes aus), stop / start (Server aus/ein), quit
"""
import json
import os
import socket
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent


def setup(base: Path, seconds: float = 2.0, port: int = 0, **cfg):
    """Fenster mit eigenem Datenordner; gibt (QApplication, MainWindow, Port) zurück."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("TRANSKRIPTOR_CONFIG_DIR", str(base / "config"))
    os.environ.setdefault("TRANSKRIPTOR_DATA_DIR", str(base / "data"))
    os.environ["TRANSKRIPTOR_REMOTE_LOCAL"] = "1"
    sys.path.insert(0, str(HERE.parent / "src"))
    from PySide6.QtWidgets import QApplication

    from transkriptor import app as appmod, gpu, i18n, runner, settings
    from transkriptor.remote import netinfo

    netinfo.host_name = lambda: "Demo-PC"
    if os.environ.get("TRANSKRIPTOR_DEMO_LAN"):  # für Bildschirmfotos: Verbindung wie im WLAN, eingerichtete Grafikkarte
        netinfo.classify = lambda address: "lan"
        gpu.pack_installed = lambda: True
        cfg.setdefault("gpu_probe", {"ok": True, "key": gpu.probe_key(), "name": "NVIDIA GeForce RTX 3090"})
    if os.environ.get("TRANSKRIPTOR_REAL") != "1":
        runner.JsonLineProcess.start = lambda self, args: self.proc.start(
            sys.executable, ["-X", "utf8", str(HERE / "fake_worker.py"), args[1], str(seconds)])
    if not port:
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
    qt = QApplication.instance() or QApplication(["transkriptor"])
    conf = settings.load()
    conf.update({"remote_enabled": True, "remote_port": port, "out_dir": str(base / "out"), **cfg})
    i18n.set_language(conf["ui_language"])
    win = appmod.MainWindow(conf)
    win.show()
    win.remote.restore()
    win.remote.apply_settings()
    return qt, win, port


def main():
    base = Path(sys.argv[1])
    qt, win, _ = setup(base, float(sys.argv[2]) if len(sys.argv) > 2 else 2.0, int(sys.argv[3]) if len(sys.argv) > 3 else 0,
                       **json.loads(os.environ.get("TRANSKRIPTOR_DEMO_CFG", "{}")))

    def enable(on):
        win.cfg["remote_enabled"] = on
        win.remote.apply_settings()
        return "ok"

    commands = {"pair": win.remote.pairing_link, "stop": lambda: enable(False), "start": lambda: enable(True)}

    def listen():
        print("READY", flush=True)
        for line in sys.stdin:
            fn = commands.get(line.strip())
            if fn is None:
                break
            win.remote._do_test = lambda fn=fn: {"r": fn()}
            print(win.remote._command("test", {})["r"], flush=True)
        win.remote._do_test = lambda: win.shutdown() or qt.quit() or {}
        win.remote._command("test", {})

    threading.Thread(target=listen, daemon=True).start()
    sys.exit(qt.exec())


if __name__ == "__main__":
    main()
