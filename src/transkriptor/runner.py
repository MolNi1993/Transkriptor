"""Warteschlange und Steuerung des Arbeitsprozesses (ohne Fenster).

Jede Datei ist ein Entry mit eigenem Zustand. Ein Lauf (start) arbeitet einen Plan ab: Eintraege mit gleichen
Vorgaben gehen zusammen an einen Arbeitsprozess (das Modell wird nur einmal geladen); was waehrend des Laufs
dazukommt, startet danach. Hauptfenster und Fernzugriff benutzen dieselbe Klasse.
"""

import itertools
import json
import os
import signal
import sys
import time
from dataclasses import dataclass, field

from PySide6.QtCore import QObject, QProcess, QProcessEnvironment, Signal

from . import engine, gpu, i18n, paths
from . import settings as settings_store

WAITING, RUNNING, DONE, ERROR, CANCELLED = "waiting", "running", "done", "error", "cancelled"
FINAL = (DONE, ERROR, CANCELLED)

# Meldung des Arbeitsprozesses -> Abschnitt der Verarbeitung (Schnittstelle fuer den Fernzugriff)
STAGES = {
    "st_preparing": "preparing", "st_model_download": "downloading", "st_diar_download": "downloading",
    "st_model_loading": "loading", "st_file": "reading", "st_reading": "reading",
    "st_transcribing": "transcribing", "st_diarizing": "speakers", "st_writing": "writing",
}
_ids = itertools.count(1)


@dataclass(eq=False)
class Entry:
    path: str
    name: str
    remote: bool = False                     # vom Handy gesendet
    opts: dict = field(default_factory=dict)  # Abweichungen von den Einstellungen (rec_language, diarize, num_speakers)
    id: int = field(default_factory=lambda: next(_ids))
    status: str = WAITING
    stage: str = ""
    fraction: float = 0.0
    duration: float = 0.0
    language: str = ""
    speakers: int = 0
    outputs: list = field(default_factory=list)
    error: str = ""          # "no_audio", "crash", "failed" oder ""
    error_text: str = ""
    finished: float = 0.0
    interactive: bool = True  # am PC gestartet: Abschlussmeldung als Fenster

    def reset(self):
        self.status, self.stage, self.fraction = WAITING, "", 0.0
        self.outputs, self.error, self.error_text, self.finished = [], "", "", 0.0


def gpu_ready(cfg) -> bool:
    probe = cfg.get("gpu_probe") or {}
    return bool(probe.get("ok")) and probe.get("key") == gpu.probe_key()


def subprocess_environment() -> QProcessEnvironment:
    env = QProcessEnvironment.systemEnvironment()
    env.insert("PYTHONUTF8", "1")
    env.insert("PYTHONIOENCODING", "utf-8")
    src = paths.source_root_for_pythonpath()
    old = env.value("PYTHONPATH", "")
    env.insert("PYTHONPATH", src + (os.pathsep + old if old else ""))
    return env


class JsonLineProcess(QObject):
    """QProcess-Huelle: liest '@@{json}'-Zeilen von stdout, sammelt stderr fuer Fehlerberichte."""

    message = Signal(dict)
    finished = Signal(int, bool)  # exit_code, crashed

    def __init__(self, parent=None):
        super().__init__(parent)
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.ProcessChannelMode.SeparateChannels)
        self.proc.setProcessEnvironment(subprocess_environment())
        self.proc.readyReadStandardOutput.connect(self._stdout)
        self.proc.readyReadStandardError.connect(self._stderr)
        self.proc.finished.connect(self._finished)
        self.proc.errorOccurred.connect(self._error)
        self._buf = b""
        self.err_tail = b""
        self._done = False

    def start(self, args):
        self.proc.start(paths.python_for_subprocess(), [*paths.python_flags(), "-m", "transkriptor", *args])

    def running(self) -> bool:
        return self.proc.state() != QProcess.ProcessState.NotRunning

    def kill(self):
        if self.running():
            self.proc.kill()

    def _stdout(self):
        self._buf += bytes(self.proc.readAllStandardOutput())
        while b"\n" in self._buf:
            line, _, self._buf = self._buf.partition(b"\n")
            line = line.strip()
            if line.startswith(b"@@"):
                try:
                    self.message.emit(json.loads(line[2:].decode("utf-8", "replace")))
                except ValueError:
                    pass

    def _stderr(self):
        self.err_tail = (self.err_tail + bytes(self.proc.readAllStandardError()))[-20000:]

    def _finished(self, code, status):
        if self._done:
            return
        self._done = True
        self._stdout()
        self.finished.emit(int(code), status == QProcess.ExitStatus.CrashExit)

    def _error(self, err):
        if err == QProcess.ProcessError.FailedToStart and not self._done:
            self._done = True
            self.err_tail += f"failed to start: {paths.python_for_subprocess()}".encode()
            self.finished.emit(-1, True)

    def stderr_lines(self, n=12):
        text = self.err_tail.decode("utf-8", "replace")
        lines = [ln for ln in text.splitlines() if ln.strip() and "unauthenticated requests" not in ln]
        return lines[-n:]


class Suspender:
    """Haelt einen fremden Prozess an und laesst ihn weiterlaufen (Pause ohne Mitwirkung des Arbeitsprozesses)."""

    @staticmethod
    def set(pid: int, paused: bool) -> bool:
        if not pid:
            return False
        if not paths.IS_WINDOWS:
            os.kill(pid, signal.SIGSTOP if paused else signal.SIGCONT)
            return True
        import ctypes
        from ctypes import wintypes
        k32, ntdll = ctypes.WinDLL("kernel32"), ctypes.WinDLL("ntdll")
        k32.OpenProcess.restype = wintypes.HANDLE
        k32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        k32.CloseHandle.argtypes = (wintypes.HANDLE,)
        fn = ntdll.NtSuspendProcess if paused else ntdll.NtResumeProcess
        fn.argtypes, fn.restype = (wintypes.HANDLE,), ctypes.c_long
        handle = k32.OpenProcess(0x0800, False, pid)  # PROCESS_SUSPEND_RESUME
        if not handle:
            return False
        try:
            return fn(handle) == 0
        finally:
            k32.CloseHandle(handle)


class Runner(QObject):
    list_changed = Signal()
    entry_changed = Signal(object)
    log = Signal(str, object)       # Textschluessel, Werte
    raw_log = Signal(str)
    status = Signal(str, object)
    progress = Signal(float)        # 0..1 ueber den ganzen Lauf
    running_changed = Signal(bool)
    finished = Signal(object)       # {"cancelled", "ok", "failed", "fatal", "crashed", "interactive"}
    saved = Signal(object)          # Entry mit neuen Ergebnissen

    def __init__(self, cfg, parent=None):
        super().__init__(parent)
        self.cfg = cfg
        self.entries = []
        self.plan = []          # alles, was zu diesem Lauf gehoert
        self.chunk = []         # davon beim laufenden Arbeitsprozess
        self.current = None
        self.running = False
        self.paused = False
        self.stage, self.stage_pct = "", None
        self.device, self.gpu_name = "", ""
        self.overall = 0.0
        self._worker = None
        self._job_path = ""
        self._cancel = ""       # "all", "current" oder ""
        self._fatal = None
        self._got_done = False
        self.crashed = False
        self._t0 = self._paused_at = self._paused_total = 0.0
        self._file_t0 = self._file_paused = 0.0

    # ---------------------------------------------------------------- Liste
    def add(self, path, name="", remote=False, opts=None):
        path = os.path.abspath(path)
        if any(e.path == path for e in self.entries):
            return None
        # Linux erlaubt Dateinamen, die kein gueltiges UTF-8 sind; der Anzeigename muss es sein
        name = (name or os.path.basename(path)).encode("utf-8", "replace").decode("utf-8")
        entry = Entry(path, name, remote, dict(opts or {}))
        self.entries.append(entry)
        self.list_changed.emit()
        return entry

    @property
    def active_entry(self):
        """Laufende Datei; waehrend das Modell geladen wird, die naechste."""
        return self.current or next((e for e in self.chunk if e.status == WAITING), None) if self.running else None

    def is_active(self, entry) -> bool:
        return self.running and entry in self.plan and entry.status not in FINAL

    def remove(self, entries) -> list:
        """Entfernt Eintraege, die gerade nicht verarbeitet werden; gibt die entfernten zurueck."""
        gone = [e for e in entries if e in self.entries and e is not self.current and not (self.running and e in self.chunk and e.status == WAITING)]
        for e in gone:
            self.entries.remove(e)
            if e in self.plan and e.status == WAITING:
                self.plan.remove(e)
        if gone:
            self.list_changed.emit()
        return gone

    # ---------------------------------------------------------------- Zeiten
    def _pause_sum(self) -> float:
        return self._paused_total + (time.monotonic() - self._paused_at if self.paused else 0.0)

    def elapsed(self) -> float:
        return time.monotonic() - self._t0 - self._pause_sum() if self.running else 0.0

    def eta(self):
        """Restzeit der laufenden Datei in Sekunden oder None, solange sie sich nicht schaetzen laesst."""
        e = self.current
        if not self.running or e is None or self.stage not in ("transcribing", "speakers") or e.fraction < 0.08:
            return None
        spent = time.monotonic() - self._file_t0 - (self._pause_sum() - self._file_paused)
        return max(0.0, spent * (1 - e.fraction) / e.fraction)

    # ---------------------------------------------------------------- Vorgaben
    def options(self, entry) -> dict:
        c = self.cfg
        o = {k: entry.opts.get(k, c[k]) for k in ("rec_language", "model", "diarize", "num_speakers", "timestamps", "out_format")}
        if o["rec_language"] == "lb":
            o["model"] = "lb-zls"
        elif o["model"] == "lb-zls":
            o["model"] = "large-v3"
        return o

    def out_dir(self, entry) -> str:
        if self.cfg.get("out_dir"):
            return self.cfg["out_dir"]
        return paths.default_output_dir() if entry.remote else os.path.dirname(entry.path)

    # ---------------------------------------------------------------- Ablauf
    def start(self, entries=None, interactive=True) -> str:
        """Startet alles Unfertige (oder die genannten Eintraege). Gibt "" oder einen Fehlercode zurueck."""
        todo = list(entries) if entries is not None else [e for e in self.entries if e.status in (WAITING, ERROR, CANCELLED)]
        if not todo:
            return "empty" if not self.entries else "all_done"
        if self.running and entries is None:
            todo = [e for e in todo if e.status == WAITING and e not in self.plan]
            if not todo:
                return "busy"
        for e in todo:
            if self.is_active(e) and e in self.plan:
                continue
            e.reset()
            e.interactive = interactive
            if e in self.plan:
                self.plan.remove(e)
            self.plan.append(e)
        self.list_changed.emit()
        if self.running:
            self._update_overall()  # der Lauf ist gerade laenger geworden
            return ""
        self.plan = [e for e in self.plan if e.status == WAITING]
        self.running, self.paused, self._cancel, self._fatal = True, False, "", None
        self.overall = 0.0
        self._t0, self._paused_total = time.monotonic(), 0.0
        self.running_changed.emit(True)
        self.progress.emit(0.0)
        self._next()
        return ""

    def _next(self):
        waiting = [e for e in self.plan if e.status == WAITING and e in self.entries]
        if not waiting or self._cancel == "all":
            return self._finish()
        opts = self.options(waiting[0])
        self.chunk = [e for e in waiting if self.options(e) == opts]
        c = self.cfg
        ready = gpu_ready(c)
        if c["device"] == "cuda" and not ready:
            self.log.emit("log_gpu_not_ready", {})
        self.device = "cuda" if c["device"] in ("auto", "cuda") and ready else "cpu"
        self.gpu_name = (c.get("gpu_probe") or {}).get("name") or ""
        job = {
            "files": [{"path": e.path, "name": e.name, "out_dir": self.out_dir(e)} for e in self.chunk],
            "first": sum(1 for e in self.plan if e.status in FINAL), "total": len(self.plan),
            "language": None if opts["rec_language"] == "auto" else opts["rec_language"],
            "model": opts["model"], "device": self.device, "gpu_name": self.gpu_name,
            "ui_lang": i18n.get_language(), "timestamps": opts["timestamps"],
            "diarize": opts["diarize"], "num_speakers": opts["num_speakers"],
            "formats": ["txt", "pdf"] if opts["out_format"] == "both" else [opts["out_format"]],
        }
        self._job_path = os.path.join(paths.jobs_dir(), f"job-{int(time.time() * 1000)}.json")
        with open(self._job_path, "w", encoding="utf-8") as fh:
            json.dump(job, fh)
        self._got_done = False
        self._set_stage("st_preparing", {})
        self._worker = JsonLineProcess(self)
        self._worker.message.connect(self._message)
        self._worker.finished.connect(self._ended)
        self._worker.start(["--worker", self._job_path])

    def _update_overall(self):
        done = sum(1 for e in self.plan if e.status in FINAL)
        part = self.current.fraction if self.current is not None else 0.0
        self.overall = min(1.0, (done + part) / max(1, len(self.plan)))
        self.progress.emit(self.overall)

    def _set_stage(self, key, args):
        self.stage = STAGES.get(key, self.stage)
        self.stage_pct = args.get("pct")
        if self.current is not None and self.stage:
            self.current.stage = self.stage
        self.status.emit(key, args)

    def _entry(self, index):
        return self.chunk[index] if isinstance(index, int) and 0 <= index < len(self.chunk) else None

    def _message(self, m):
        t = m.get("t")
        if t == "log":
            self.log.emit(m.get("key", ""), m.get("args") or {})
        elif t == "status":
            self._set_stage(m.get("key", ""), m.get("args") or {})
        elif t == "file_start":
            e = self._entry(m.get("index"))
            if e is not None:
                self.current = e
                e.status, e.fraction = RUNNING, 0.0
                self._file_t0, self._file_paused = time.monotonic(), self._pause_sum()
                self.entry_changed.emit(e)
        elif t == "progress":
            if self.paused:
                return  # kam noch aus dem Puffer, als der Arbeitsprozess schon angehalten war
            value = float(m.get("overall", 0))
            if self.current is not None:
                self.current.fraction = max(0.0, min(1.0, value * len(self.chunk) - self.chunk.index(self.current)))
                self._update_overall()
            elif len(self.chunk) == len(self.plan):
                self.overall = value
                self.progress.emit(value)
        elif t == "file_done":
            e = self._entry(m.get("index"))
            if e is not None:
                e.outputs = list(m.get("outputs", []))
                e.duration, e.language = float(m.get("duration") or 0), m.get("language") or ""
                e.speakers = int(m.get("speakers") or 0)
                self._close(e, DONE)
                self.saved.emit(e)
        elif t == "file_error":
            e = self._entry(m.get("index"))
            if e is not None:
                self._close(e, ERROR, m.get("code") or "failed", m.get("error") or "")
        elif t == "done":
            self._got_done = True
        elif t == "fatal":
            self._got_done = True
            self._fatal = m.get("error", "")
            self.raw_log.emit(self._fatal)

    def _close(self, e, status, error="", text=""):
        e.status, e.stage, e.error, e.error_text, e.finished = status, "", error, text, time.time()
        if status == DONE:
            e.fraction = 1.0
        if self.current is e:
            self.current = None
        self.entry_changed.emit(e)

    def _ended(self, code, crashed):
        worker, self._worker = self._worker, None
        try:
            os.remove(self._job_path)
        except OSError:
            pass
        was_paused, self.paused = self.paused, False
        if was_paused:
            self._paused_total += time.monotonic() - self._paused_at
        if self._cancel:
            self.log.emit("log_cancelled", {})
            for e in [self.active_entry] if self._cancel == "current" else [e for e in self.plan if e.status not in FINAL]:
                if e is not None:
                    self._close(e, CANCELLED)
            if self._cancel == "current":
                self._cancel = ""
                return self._next()
            return self._finish()
        self.crashed = not self._got_done
        if self._fatal is not None:   # Modell nicht ladbar: betrifft alle Eintraege dieses Laufs
            for e in self.chunk:
                if e.status not in FINAL:
                    self._close(e, ERROR, "failed", self._fatal)
            return self._finish()
        if self.crashed:
            self.log.emit("log_crash", {"code": code})
            for line in worker.stderr_lines():
                self.raw_log.emit("    " + line)
            if self.device == "cuda":
                self.cfg["gpu_probe"] = {}
                settings_store.save(self.cfg)
                self.log.emit("log_crash_gpu", {})
            victim = self.current or next((e for e in self.chunk if e.status not in FINAL), None)
            if victim is not None:
                self._close(victim, ERROR, "crash")
            return self._finish()
        self._next()

    def _finish(self):
        plan, self.plan, self.chunk, self.current = self.plan, [], [], None
        cancelled, self._cancel = self._cancel == "all", ""
        ok, failed = (sum(1 for e in plan if e.status == s) for s in (DONE, ERROR))
        crashed, self.crashed = self.crashed and self._fatal is None, False
        self.running, self.paused, self.stage, self.stage_pct = False, False, "", None
        self.overall = 0.0 if cancelled else 1.0
        self.progress.emit(self.overall)
        if cancelled:
            self.status.emit("st_cancelled", {})
        elif crashed or self._fatal is not None:
            self.status.emit("st_failed", {})
        else:
            self.status.emit("st_done", {"ok": ok, "n": len(plan)})
        self.running_changed.emit(False)
        self.list_changed.emit()
        self.finished.emit({"cancelled": cancelled, "ok": ok, "failed": failed, "fatal": self._fatal or "",
                            "crashed": crashed, "interactive": any(e.interactive for e in plan)})

    # ---------------------------------------------------------------- Bedienung
    def set_paused(self, on: bool) -> bool:
        if not self.running or self._worker is None or on == self.paused:
            return False
        if not Suspender.set(int(self._worker.proc.processId()), on):
            return False
        if on:
            self._paused_at = time.monotonic()
        else:
            self._paused_total += time.monotonic() - self._paused_at
        self.paused = on
        self.running_changed.emit(True)
        return True

    def cancel(self, only_current=False):
        if not self.running or self._worker is None:
            return
        self._cancel = "current" if only_current else "all"
        self._worker.kill()

    def shutdown(self):
        """Beim Beenden: Arbeitsprozess sofort stoppen."""
        if self._worker is not None:
            self._cancel = "all"
            self._worker.kill()
            self._worker.proc.waitForFinished(3000)
