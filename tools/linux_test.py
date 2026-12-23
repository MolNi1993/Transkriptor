"""Prueft ein fertiges Linux-Paket (AppImage oder installiertes .deb) von aussen, nur mit der Python-Standardbibliothek.

Aufruf:  python3 tools/linux_test.py <programm> <testmedia> [modell]
Beispiel: xvfb-run -a dbus-run-session python3 tools/linux_test.py dist/Transkriptor-v3.0.0-linux-x86_64.AppImage testmedia

Benoetigt einen (auch virtuellen) X11-Bildschirm. Einstellungen und Daten liegen in einem eigenen, leeren Ordner.
"""
import glob
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time

PROGRAM, MEDIA = os.path.abspath(sys.argv[1]) if os.sep in sys.argv[1] else sys.argv[1], os.path.abspath(sys.argv[2])
MODEL = sys.argv[3] if len(sys.argv) > 3 else "tiny"
TMP = tempfile.mkdtemp(prefix="transkriptor-linuxtest-")
DATA, CONFIG, HOME = (os.path.join(TMP, d) for d in ("data", "config", "home"))
os.makedirs(HOME)
ENV = {**os.environ, "TRANSKRIPTOR_DATA_DIR": DATA, "TRANSKRIPTOR_CONFIG_DIR": CONFIG, "HOME": HOME,
       "XDG_CONFIG_HOME": os.path.join(HOME, ".config"), "XDG_DATA_HOME": os.path.join(HOME, ".local/share"),
       "PYTHONPATH": "/nirgendwo", "PYTHONHOME": "/nirgendwo"}  # darf das mitgelieferte Python nicht stoeren
results = []


def check(name, good, info=""):
    results.append((name, bool(good)))
    print(("OK    " if good else "FEHLER ") + name + (f"  [{info}]" if info and not good else ""), flush=True)


def run(*args, timeout=900):
    return subprocess.run([PROGRAM, *args], env=ENV, capture_output=True, text=True, timeout=timeout)


def until(condition, seconds=30):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        value = condition()
        if value:
            return value
        time.sleep(0.2)
    return None


def processes(marker):
    """Laufende Prozesse, deren Befehlszeile marker enthaelt: {pid: Befehlszeile}"""
    out = {}
    for path in glob.glob("/proc/[0-9]*/cmdline"):
        try:
            with open(path, "rb") as fh:
                line = fh.read().replace(b"\0", b" ").decode("utf-8", "replace")
            with open(os.path.join(os.path.dirname(path), "stat")) as fh:
                zombie = fh.read().rsplit(")", 1)[1].split()[0] == "Z"
        except OSError:
            continue
        if marker in line and not zombie:
            out[int(path.split("/")[2])] = line
    return out


def settings(**values):
    os.makedirs(CONFIG, exist_ok=True)
    with open(os.path.join(CONFIG, "settings.json"), "w", encoding="utf-8") as fh:
        json.dump({"ui_language": "en", "model": MODEL, "device": "cpu", **values}, fh)


def gui(*args):
    """Startet das Programm mit Fenster; gibt (Prozess, PID des Python-Prozesses) zurueck."""
    before = set(processes("-m transkriptor"))
    proc = subprocess.Popen([PROGRAM, *args], env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    pid = until(lambda: next((p for p in processes("-m transkriptor") if p not in before), None), 20)
    return proc, pid


def main():
    # 1. ohne Fenster
    version = run("--version")
    check("Version", re.fullmatch(r"Transkriptor \d+\.\d+\.\d+\n", version.stdout), version.stdout + version.stderr)
    files = [f for f in sorted(os.listdir(MEDIA)) if not f.startswith(".") and not f.endswith(".wav")]
    odd = os.path.join(TMP, "Größe & Maß „100 %“.mp3")
    with open(os.path.join(MEDIA, "dialog_de.mp3"), "rb") as src, open(odd, "wb") as dst:
        dst.write(src.read())
    broken_name = os.fsencode(TMP) + b"/kaputt-\xff\xfe.mp3"   # kein gueltiges UTF-8, unter Linux erlaubt
    with open(odd, "rb") as src, open(broken_name, "wb") as dst:
        dst.write(src.read())
    out = os.path.join(TMP, "out")
    paths = [os.path.join(MEDIA, f) for f in files] + [odd, os.fsdecode(broken_name)]
    job = os.path.join(TMP, "job.json")
    with open(job, "w") as fh:
        json.dump({"files": paths, "language": None, "model": MODEL, "device": "cpu", "gpu_name": "", "ui_lang": "de", "timestamps": True,
                   "diarize": True, "num_speakers": 0, "formats": ["txt", "pdf"], "out_dir": out}, fh)
    work = run("--worker", job, timeout=3600)
    messages = [json.loads(ln[2:]) for ln in work.stdout.splitlines() if ln.startswith("@@")]
    done = [m for m in messages if m["t"] == "file_done"]
    check(f"Arbeitsprozess: {len(done)} von {len(paths) - 1} Aufnahmen", len(done) == len(paths) - 1 and messages[-1]["t"] == "done",
          work.stdout[-300:] + work.stderr[-600:])
    check("Datei ohne Ton gemeldet", [m["code"] for m in messages if m["t"] == "file_error"] == ["no_audio"])
    german = next((m for m in done if m["outputs"][0].endswith("dialog_de.txt")), {})
    check("Sprache und zwei Sprecher erkannt", (german.get("language"), german.get("speakers")) == ("de", 2), german)
    with open(os.path.join(out, "dialog_de.txt"), encoding="utf-8") as fh:
        text = fh.read()
    check("Text plausibel, Zeilenenden von Linux", "Donnerstag" in text and "\r" not in text, text[:300])
    with open(os.path.join(out, "dialog_de.pdf"), "rb") as fh:
        pdf = fh.read()
    check("PDF mit eingebetteter Noto-Schrift", pdf.startswith(b"%PDF") and b"NotoSans" in pdf)
    probe = run("--gpu-probe")
    check("GPU-Pruefung antwortet", '"ok": ' in probe.stdout, probe.stdout + probe.stderr)

    # 2. mit Fenster: zweiter Start gibt Dateien weiter, SIGTERM beendet sauber
    settings()
    proc, pid = gui()
    time.sleep(3)
    check("Fenster laeuft", proc.poll() is None and pid, proc.poll())
    if pid:
        with open(f"/proc/{pid}/comm") as fh:
            check("Prozessname", fh.read().strip() == "transkriptor")
    started = time.monotonic()
    second = run(os.path.join(MEDIA, "dialog_fr.mp3"), os.fsdecode(broken_name), timeout=30)
    check("zweiter Start uebergibt an das laufende Programm", second.returncode == 0 and time.monotonic() - started < 10 and proc.poll() is None)
    time.sleep(1)
    if pid:
        os.kill(pid, signal.SIGTERM)
    ended = until(lambda: proc.poll() is not None, 20)
    with open(os.path.join(CONFIG, "settings.json"), encoding="utf-8") as fh:
        saved = json.load(fh)
    check("SIGTERM: sauber beendet, Einstellungen gespeichert", ended and proc.returncode == 0 and saved.get("window_geometry"), proc.returncode)
    output = proc.stdout.read()
    problems = [ln for ln in output.splitlines() if re.search(r"error|traceback|could not|cannot", ln, re.I)]
    check("keine Fehlermeldungen beim Start", not problems, problems[:4])

    # 3. hartes Ende: der Arbeitsprozess bleibt nicht zurueck, auch nicht angehalten
    parent = subprocess.Popen(["sh", "-c", f'"{PROGRAM}" --worker "{job}" & wait'], env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    worker = until(lambda: next(iter(processes(f"--worker {job}").keys() - {parent.pid}), None), 20)
    time.sleep(1.5)
    workers = [p for p, line in processes(f"--worker {job}").items() if "-m transkriptor" in line]
    for p in workers:
        with open(f"/proc/{p}/stat") as fh:
            direct_parent = int(fh.read().rsplit(")", 1)[1].split()[1])   # sh, bei --appimage-extract-and-run dessen Starter
        os.kill(p, signal.SIGSTOP)
        os.kill(direct_parent, signal.SIGKILL)
    parent.kill()
    parent.wait()
    check("Arbeitsprozess endet mit dem Programm", worker and workers and until(lambda: not any(p in processes(job) for p in workers), 10), workers)
    for p in processes(job):
        os.kill(p, signal.SIGKILL)

    # 4. Startmenue
    entry = run("--add-to-menu").stdout.strip()
    with open(entry, encoding="utf-8") as fh:
        lines = dict(ln.split("=", 1) for ln in fh.read().splitlines() if "=" in ln)
    check("Startmenue-Eintrag", lines.get("Name") == "Transkriptor" and lines.get("Exec", "").endswith(" %F") and os.path.basename(PROGRAM) in lines["Exec"], lines)
    run("--remove-from-menu")
    check("Startmenue-Eintrag entfernt", not os.path.exists(entry))

    failed = [n for n, good in results if not good]
    print(f"\n{len(results) - len(failed)}/{len(results)} Pruefungen bestanden", failed or "")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
