"""Verbindet den Server mit der Oberfläche.

Alle Zugriffe auf Fenster, Warteschlange und Einstellungen laufen im GUI-Thread: Der Zustand wird dort
regelmäßig abgebildet (``Hub.publish``), Befehle der Server-Threads werden per Signal dorthin übergeben.
"""
from __future__ import annotations

import base64
import json
import logging
import os
import threading
from pathlib import Path

from PySide6.QtCore import QObject, Qt, QTimer, Signal

from .. import APP_DISPLAY_NAME, __version__, engine, paths
from .. import settings as settings_store
from ..runner import FINAL, WAITING, Entry, gpu_ready
from . import inbox, netinfo
from .history import History, file_key
from .server import CommandError, Hub, ServerRunner
from .store import DeviceStore
from .system import system

log = logging.getLogger(__name__)

COMMAND_TIMEOUT = 20
LANGUAGES = ("auto", "de", "fr", "en", "lb")
SCHEME = "transkriptor"


def _local_only() -> bool:
    return os.environ.get("TRANSKRIPTOR_REMOTE_LOCAL") == "1"


class RemoteBridge(QObject):
    changed = Signal()  # Server gestartet/beendet, Gerät gekoppelt …
    paired = Signal(str)
    _invoke = Signal(object)

    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.queue = win.runner
        self.cfg = win.cfg
        folder = Path(paths.remote_dir())
        self.store = DeviceStore(folder / "devices.json")
        self.history = History(folder / "transcripts.json")
        self.hub = Hub()
        self.runner = ServerRunner(folder, self.hub, self.store)
        self.error = ""  # Grund, falls der Start fehlschlug
        self._files: dict[str, Path] = {}
        self._slow: dict = {}
        self._tick = 0

        self.hub.command = self._command
        self.hub.find_file = lambda key: self._files.get(key) or self.history.find(key)
        self.hub.library = self.history.transcripts
        self.hub.accepts = lambda ext: ext in engine.SUPPORTED_EXTS
        self.hub.route_allowed = self._route_allowed
        self.hub.on_paired = self.paired.emit
        self._invoke.connect(self._run_invoked, Qt.ConnectionType.QueuedConnection)
        self.paired.connect(lambda *_: self.changed.emit())
        self.queue.saved.connect(self._saved)
        self.queue.list_changed.connect(self._remember)
        self.queue.entry_changed.connect(lambda *_: self._remember())
        self._index: list = []

        self.timer = QTimer(self)
        self.timer.setInterval(400)
        self.timer.timeout.connect(self.publish)

    # ------------------------------------------------------------ Ein/Aus
    def apply_settings(self) -> None:
        """Server passend zu den Einstellungen starten, neu starten oder beenden."""
        c = self.cfg
        want = c["remote_enabled"] and (c["remote_lan"] or c["remote_tailscale"])
        self.error = ""
        if want and (not self.runner.running or self.runner.port != c["remote_port"]):
            try:
                # Tests: nur auf dem eigenen Rechner erreichbar (keine Firewall-Rückfrage)
                self.runner.start(c["remote_port"], "127.0.0.1" if _local_only() else "0.0.0.0")
            except OSError as e:
                self.error = "port"
                log.error("Fernzugriff: Port %s nicht verfügbar (%s)", c["remote_port"], e.strerror or e)
            except Exception:  # noqa: BLE001
                self.error = "start"
                log.exception("Fernzugriff konnte nicht gestartet werden")
        elif not want and self.runner.running:
            self.runner.stop()
        if self.runner.running:
            self._tick = 0
            self.publish()
            self.timer.start()
        else:
            self.timer.stop()
        system.keep_awake(self.runner.running and bool(c["remote_keep_awake"]))
        self.win.update_tray()
        self.changed.emit()

    def stop(self) -> None:
        self.timer.stop()
        self.runner.stop()
        system.keep_awake(False)

    def _route_allowed(self, route: str) -> bool:
        if route == "lan":
            return bool(self.cfg["remote_lan"])
        if route == "tailscale":
            return bool(self.cfg["remote_tailscale"])
        return route == "local" and _local_only()

    def active_addresses(self) -> dict[str, list[str]]:
        if _local_only():
            return {"lan": ["127.0.0.1"], "tailscale": []}
        a = netinfo.addresses()
        return {"lan": a["lan"] if self.cfg["remote_lan"] else [], "tailscale": a["tailscale"] if self.cfg["remote_tailscale"] else []}

    def pairing_link(self) -> str:
        """Öffnet eine Kopplung und liefert den Inhalt des QR-Codes."""
        a = self.active_addresses()
        data = {
            "v": 1, "n": netinfo.host_name(), "i": self.store.server_id, "p": self.runner.port,
            "l": a["lan"], "t": a["tailscale"], "f": self.runner.fingerprint, "c": self.store.open_pairing(),
        }
        raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        return f"{SCHEME}://pair?d=" + base64.urlsafe_b64encode(raw).decode().rstrip("=")

    # ------------------------------------------------------------ Aufnahmen vom Handy über Neustarts retten
    def _remember(self) -> None:
        index = [{"folder": Path(e.path).parent.name, "file": Path(e.path).name, "name": e.name, "opts": e.opts}
                 for e in self.queue.entries if e.remote and e.status not in ("done", "cancelled") and e.error != "no_audio"]
        if index != self._index:
            self._index = index
            inbox.save_index(index)

    def restore(self) -> None:
        for e in inbox.restore():
            self.queue.add(e["path"], str(e.get("name") or ""), remote=True, opts=e.get("opts") or {})
        self._remember()

    def _saved(self, e: Entry) -> None:
        if self.runner.running:
            self.history.add(e.name, e.outputs, e.duration, e.language, e.speakers)

    # ------------------------------------------------------------ Zustand (GUI-Thread)
    def _slow_state(self) -> dict:
        """Angaben, für die Dateien oder Netzadressen gelesen werden – alle 10 s neu ermitteln."""
        if self._tick % 25 == 0 or not self._slow:
            self._slow = {
                "addresses": self.active_addresses(),
                "models": [{"id": m, "name": engine.model_label(m), "size_mb": engine.MODEL_SIZES_MB[m],
                            "installed": engine.installed_model(m, paths.models_dir()) is not None} for m in engine.MODEL_ORDER],
            }
        self._tick += 1
        return self._slow

    def publish(self) -> None:
        try:
            self.hub.publish(self._snapshot())
        except Exception:  # noqa: BLE001
            log.exception("Fernzugriff: Zustand konnte nicht ermittelt werden")

    def _snapshot(self) -> dict:
        q, c, slow = self.queue, self.cfg, self._slow_state()
        self.win._collect_cfg()
        files: dict[str, Path] = {}
        items = []
        for e in q.entries:
            outs = []
            for o in e.outputs:
                k = file_key(o)
                files[k] = Path(o)
                outs.append({"key": k, "name": os.path.basename(o)})
            items.append({
                "id": e.id, "name": e.name, "status": e.status, "stage": e.stage if e is q.current else "",
                "fraction": round(e.fraction, 3), "seconds": round(e.duration), "language": e.language, "speakers": e.speakers,
                "error": e.error, "error_text": e.error_text, "outputs": outs, "remote": e.remote,
                "queued": q.running and e.status == WAITING and e in q.plan,
            })
        self._files = files
        active = q.active_entry
        eta = q.eta()
        return {
            "app": APP_DISPLAY_NAME, "version": __version__, "server": netinfo.host_name(), "server_id": self.store.server_id,
            "port": self.runner.port, "lan": slow["addresses"]["lan"], "tailscale": slow["addresses"]["tailscale"],
            "running": q.running, "paused": q.paused, "current": active.id if active else None,
            "stage": q.stage if q.running else "", "stage_pct": q.stage_pct if q.running else None,
            "progress": round(q.overall, 3) if q.running else 0.0,
            "batch_done": sum(1 for e in q.plan if e.status in FINAL), "batch_total": len(q.plan),
            "elapsed": int(q.elapsed()), "eta": None if eta is None else int(eta),
            "device": q.device if q.running else "", "gpu": (c.get("gpu_probe") or {}).get("name") or "", "gpu_ready": gpu_ready(c),
            "items": items,
            "settings": {k: c[k] for k in ("rec_language", "model", "device", "out_format", "timestamps", "diarize", "num_speakers")},
            "models": slow["models"], "formats": sorted(e.lstrip(".") for e in engine.SUPPORTED_EXTS),
        }

    # ------------------------------------------------------------ Befehle
    def _command(self, name: str, args: dict) -> dict:
        """Aus einem Server-Thread: Befehl im GUI-Thread ausführen und auf das Ergebnis warten."""
        box = {"name": name, "args": args, "event": threading.Event(), "result": None, "error": None, "dropped": False,
               "lock": threading.Lock()}
        self._invoke.emit(box)
        if not box["event"].wait(COMMAND_TIMEOUT):
            with box["lock"]:
                if not box["event"].is_set():
                    box["dropped"] = True  # später nicht mehr ausführen, die App hat bereits „nicht möglich“ gemeldet
                    raise CommandError("app_busy", 503)
        if box["error"] is not None:
            raise box["error"]
        return box["result"] or {}

    def _run_invoked(self, box: dict) -> None:
        with box["lock"]:
            if box["dropped"]:
                return
            try:
                box["result"] = getattr(self, f"_do_{box['name']}")(**box["args"])
            except CommandError as e:
                box["error"] = e
            except Exception as e:  # noqa: BLE001
                log.exception("Fernzugriff: Befehl %s fehlgeschlagen", box["name"])
                box["error"] = CommandError("internal", 500)
                box["error"].__cause__ = e
            self.publish()
            box["event"].set()

    def _item(self, item_id: int) -> Entry:
        for e in self.queue.entries:
            if e.id == item_id:
                return e
        raise CommandError("item_missing", 404)

    def _start(self, entries=None) -> str:
        entries = entries if entries is not None else [e for e in self.queue.entries if e.status != "done" and not self.queue.is_active(e)]
        for e in entries or self.queue.entries:
            out = self.queue.out_dir(e)
            try:
                os.makedirs(out, exist_ok=True)
            except OSError:
                return "output_dir"
        if not entries:
            return "empty" if not self.queue.entries else "busy" if self.queue.running else "all_done"
        return self.win.start_processing(entries, interactive=False)

    def _check(self, code: str) -> dict:
        if code:
            raise CommandError(code)
        return {}

    def _do_start(self) -> dict:
        return self._check(self._start())

    def _do_restart_all(self) -> dict:
        if self.queue.running:
            raise CommandError("busy")
        return self._check(self._start(list(self.queue.entries)))

    def _running(self) -> None:
        if not self.queue.running:
            raise CommandError("not_running")

    def _do_pause(self) -> dict:
        self._running()
        self.queue.set_paused(True)
        return {}

    def _do_resume(self) -> dict:
        self._running()
        self.queue.set_paused(False)
        return {}

    def _do_cancel_current(self) -> dict:
        self._running()
        self.queue.cancel(only_current=True)
        return {}

    def _do_cancel_all(self) -> dict:
        self._running()
        self.queue.cancel()
        return {}

    def _do_clear_finished(self) -> dict:
        self.win.remove_entries([e for e in self.queue.entries if e.status in FINAL])
        return {}

    def _do_item_remove(self, id: int) -> dict:  # noqa: A002
        e = self._item(id)
        self.win.remove_entries([e])
        if e in self.queue.entries:
            raise CommandError("item_active")
        return {}

    def _do_item_retry(self, id: int) -> dict:  # noqa: A002
        e = self._item(id)
        if self.queue.is_active(e):
            raise CommandError("item_active")
        if not os.path.isfile(e.path):
            raise CommandError("file_missing", 404)
        return self._check(self._start([e]))

    @staticmethod
    def _options(raw: dict) -> dict:
        """Vorgaben zu einer einzelnen Aufnahme (Textwerte aus der Adresse der Anfrage)."""
        out: dict = {}
        if "language" in raw:
            if raw["language"] not in LANGUAGES:
                raise CommandError("bad_setting", 400)
            out["rec_language"] = raw["language"]
        if "diarize" in raw:
            out["diarize"] = raw["diarize"] == "1"
        if "num_speakers" in raw:
            if raw["num_speakers"] not in [str(n) for n in (0, *range(2, 11))]:
                raise CommandError("bad_setting", 400)
            out["num_speakers"] = int(raw["num_speakers"])
        return out

    def _do_add_file(self, path: str, name: str, opts: dict, start: bool) -> dict:
        e = self.queue.add(path, inbox.safe_name(name), remote=True, opts=self._options(opts))
        log.info("Fernzugriff: Aufnahme empfangen (%.1f MB)", os.path.getsize(path) / 2**20)
        # ein nicht möglicher Start ist kein Fehler der Übertragung
        return {"id": e.id, "start_error": self._start([e]) if start else ""}

    def _do_settings(self, **new) -> dict:
        w = self.win
        combos = {"rec_language": w.cmb_lang, "model": w.cmb_model, "device": w.cmb_device, "out_format": w.cmb_format,
                  "num_speakers": w.cmb_speakers}
        checks = {"timestamps": w.chk_ts, "diarize": w.chk_diar}
        for k, v in new.items():
            if not (k in combos and isinstance(v, (str, int)) and combos[k].findData(v) >= 0 or k in checks and isinstance(v, bool)):
                raise CommandError("bad_setting", 400)
        # über die Bedienelemente setzen, damit Fenster und Einstellungen übereinstimmen (Modell und Sprache hängen zusammen)
        for k, v in new.items():
            if k in combos:
                combos[k].setCurrentIndex(combos[k].findData(v))
            else:
                checks[k].setChecked(v)
        w._collect_cfg()
        settings_store.save(self.cfg)
        return {}
