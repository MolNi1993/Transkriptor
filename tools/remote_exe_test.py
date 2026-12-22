"""Prüft das installierte Programm (Transkriptor.exe) über den Fernzugriff mit dem echten Arbeitsprozess.

Aufruf: python tools/remote_exe_test.py <Transkriptor.exe> <arbeitsordner> <aufnahme> [--device cpu|cuda] [--model tiny] [--language de] [--gpu-dir <ordner>] [--expect <wort>]
Der Arbeitsordner enthält danach Einstellungen, Daten und Ergebnisse; die eigene Installation bleibt unberührt.
"""
import argparse
import hashlib
import http.client
import json
import os
import shutil
import ssl
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote

ap = argparse.ArgumentParser()
ap.add_argument("exe")
ap.add_argument("base")
ap.add_argument("media")
ap.add_argument("--device", default="cpu")
ap.add_argument("--model", default="tiny")
ap.add_argument("--language", default="de")
ap.add_argument("--gpu-dir")
ap.add_argument("--expect", default="")
A = ap.parse_args()
PORT, TOKEN = 47988, "test-" + os.urandom(16).hex()
base, bad = Path(A.base), []
shutil.rmtree(base, ignore_errors=True)
(base / "data/remote").mkdir(parents=True)
(base / "config").mkdir()
(base / "config/settings.json").write_text(json.dumps({
    "remote_enabled": True, "remote_port": PORT, "model": A.model, "device": A.device, "out_dir": str(base / "out"), "rec_language": A.language, "diarize": True}))
(base / "data/remote/devices.json").write_text(json.dumps({"server_id": "test", "devices": [
    {"id": "1", "name": "Test", "token_hash": hashlib.sha256(TOKEN.encode()).hexdigest(), "created": 1.0}]}))
env = {**os.environ, "TRANSKRIPTOR_CONFIG_DIR": str(base / "config"), "TRANSKRIPTOR_DATA_DIR": str(base / "data"), "TRANSKRIPTOR_REMOTE_LOCAL": "1"}
if A.gpu_dir:  # vorhandene CUDA-Bibliotheken statt des heruntergeladenen GPU-Pakets
    (base / "data/gpu").mkdir()
    for f in Path(A.gpu_dir).iterdir():
        if f.name.lower().startswith(("cublas", "cudnn")) and f.suffix.lower() == ".dll":
            shutil.copy2(f, base / "data/gpu")
    (base / "data/gpu/pack.json").write_text("{}")
if A.device == "cuda":
    probe = subprocess.run([str(Path(A.exe).parent / "python/python.exe"), "-X", "utf8", "-m", "transkriptor", "--gpu-probe"],
                           env=env, capture_output=True, timeout=300).stdout.decode("utf-8", "replace")
    result = json.loads(probe.split("@@")[-1]) if "@@" in probe else {"error": probe}
    print("       GPU-Prüfung:", result, flush=True)
    conf = base / "config/settings.json"
    conf.write_text(json.dumps({**json.loads(conf.read_text()), "gpu_probe": result}))
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE


def ok(name, cond, info=""):
    print(("ok     " if cond else "FEHLER ") + name, "" if cond else str(info)[:800], flush=True)
    if not cond:
        bad.append(name)


def req(method, path, body=None, raw=False):
    c = http.client.HTTPSConnection("127.0.0.1", PORT, context=ctx, timeout=60)
    c.request(method, "/api/v1" + path, body=body, headers={"Authorization": "Bearer " + TOKEN})
    r = c.getresponse()
    data = r.read()
    c.close()
    return data if raw else json.loads(data)


def wait(pred, timeout, what):
    end, last = time.time() + timeout, ""
    while time.time() < end:
        s = req("GET", "/state")
        now = f"{s['stage']} {s['device']}"
        if now != last:
            print(f"       {time.strftime('%X')} {now}", flush=True)
            last = now
        if pred(s):
            return s
        time.sleep(0.5)
    raise TimeoutError(f"{what}: {json.dumps(s, ensure_ascii=False)[:1500]}")


p = subprocess.Popen([A.exe, "--tray"], env=env)
try:
    t0 = time.time()
    while True:
        try:
            req("GET", "/hello")
            break
        except OSError:
            if time.time() - t0 > 60 or p.poll() is not None:
                raise RuntimeError(f"Programm antwortet nicht (Ende {p.poll()})") from None
            time.sleep(0.3)
    ok(f"Programm gestartet, Server erreichbar nach {time.time() - t0:.1f} s", True)
    second = subprocess.run([A.exe, "--tray"], env=env, timeout=30)
    ok("zweiter Start beendet sich, das erste Programm läuft weiter", second.returncode == 0 and p.poll() is None, second)
    s = req("GET", "/state")
    print("      ", s["app"], s["version"], "| GPU bereit:", s["gpu_ready"], s["gpu"], "| installiert:", [m["id"] for m in s["models"] if m["installed"]])
    if A.device == "cuda" and not s["gpu_ready"]:
        cfg = json.loads((base / "config/settings.json").read_text(encoding="utf-8"))
        print("       GPU-Prüfung fehlt:", cfg.get("gpu_probe"))
    media = Path(A.media)
    name = "Prüfung Größe" + media.suffix
    r = req("POST", f"/upload?name={quote(name)}&id=exe-test-1&start=1", media.read_bytes())
    ok("gesendet und gestartet", r.get("start_error") == "", r)
    s = wait(lambda s: s["stage"] == "transcribing" or not s["running"], 400, "Transkription beginnt")
    if s["running"]:
        req("POST", "/action/pause", b"{}")
        a = req("GET", "/state")
        time.sleep(3)
        b = req("GET", "/state")
        ok("Pause hält den Arbeitsprozess an", not a["running"] or a["paused"] and a["progress"] == b["progress"], (a["progress"], b["progress"]))
        if a["running"]:
            req("POST", "/action/resume", b"{}")
    s = wait(lambda s: not s["running"], 900, "fertig")
    it = s["items"][0]
    ok("fertig", it["status"] == "done", it)
    lib = req("GET", "/library")["transcripts"]
    ok("Transkript in der Liste", len(lib) == 1 and len(lib[0]["files"]) == 2, lib)
    text = req("GET", "/files/" + next(f["key"] for f in lib[0]["files"] if f["name"].endswith(".txt")), raw=True).decode("utf-8-sig")
    print("\n".join("       | " + ln for ln in text.splitlines()[:12]))
    ok("Text plausibel", A.expect.lower() in text.lower() and len(text) > 200, text)
    pdf = req("GET", "/files/" + next(f["key"] for f in lib[0]["files"] if f["name"].endswith(".pdf")), raw=True)
    ok("PDF gültig", pdf[:5] == b"%PDF-" and len(pdf) > 5000, len(pdf))
except Exception as e:  # noqa: BLE001
    ok("Ablauf", False, repr(e))
finally:
    p.kill()
    p.wait()
print(f"{'bestanden' if not bad else 'NICHT bestanden'} {bad or ''}")
sys.exit(1 if bad else 0)
