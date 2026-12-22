"""Prüft den Fernzugriff von außen: echtes Hauptfenster (ohne Bildschirm), HTTPS-Client, Attrappe statt Whisper.

Aufruf: python tools/remote_test.py
"""
import base64
import hashlib
import http.client
import json
import os
import re
import socket
import ssl
import sys
import tempfile
import threading
import time
import traceback
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import remote_demo  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="transkriptor-remote-"))
qt, w, PORT = remote_demo.setup(TMP, seconds=1.6)
from transkriptor.remote import inbox, netinfo, server as srv  # noqa: E402

ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
checks = []


def ok(name, cond, info=""):
    checks.append((name, bool(cond)))
    print(("ok     " if cond else "FEHLER ") + name, info if not cond else "", flush=True)


class Client:
    def __init__(self, token=None):
        self.token, self.c = token, None

    def req(self, method, path, body=None, headers=None, raw=False):
        h = dict(headers or {})
        if self.token:
            h["Authorization"] = "Bearer " + self.token
        if isinstance(body, dict):
            body = json.dumps(body).encode()
        for attempt in (0, 1):
            if self.c is None:
                self.c = http.client.HTTPSConnection("127.0.0.1", PORT, context=ctx, timeout=40)
            try:
                self.c.request(method, "/api/v1" + path, body=body, headers=h)
                r = self.c.getresponse()
                data = r.read()
                break
            except (http.client.HTTPException, OSError):
                self.c.close()
                self.c = None
                if attempt:
                    raise
        if r.getheader("Connection") == "close":
            self.c.close()
            self.c = None
        return (r, data) if raw else (r.status, json.loads(data or b"{}"))

    def up(self, name, data=b"x" * 5000, uid=None, start=1, **q):
        uid = uid or os.urandom(8).hex()
        extra = "".join(f"&{k}={quote(str(v))}" for k, v in q.items())
        return self.req("POST", f"/upload?name={quote(name)}&id={uid}&start={start}{extra}", data)


def gui(fn):
    """Funktion im GUI-Thread ausführen."""
    box = []
    w.remote._do_test = lambda: box.append(fn()) or {}
    w.remote._command("test", {})
    return box[0]


def wait(c, pred, timeout=60, what=""):
    rev, end = 0, time.monotonic() + timeout
    while time.monotonic() < end:
        _, s = c.req("GET", f"/state?since={rev}&wait=3")
        rev = s["rev"]
        if pred(s):
            return s
    raise AssertionError(f"Zeitüberschreitung ({what}): " + str({k: s[k] for k in ("running", "paused", "stage")}) + str([(i["name"], i["status"]) for i in s["items"]]))


def item(s, name):
    return next(i for i in s["items"] if i["name"] == name)


def run():
    c = Client()
    st, d = c.req("GET", "/hello")
    ok("hello ohne Kopplung", st == 200 and d["app"] == "transkriptor")
    ok("Zustand ohne Schlüssel gesperrt", c.req("GET", "/state")[0] == 401)
    ok("falscher Schlüssel gesperrt", Client("falsch").req("GET", "/state")[0] == 401)
    ok("Koppeln ohne offenen Code", c.req("POST", "/pair", {"code": "", "device": "x"})[0] == 403)
    raw = gui(w.remote.pairing_link).split("d=")[1]
    qr = json.loads(base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)))
    with socket.create_connection(("127.0.0.1", PORT)) as s0, ctx.wrap_socket(s0) as s1:
        der = s1.getpeercert(True)
        ok("TLS 1.2 oder 1.3", s1.version() in ("TLSv1.3", "TLSv1.2"), s1.version())
    ok("Fingerabdruck im QR-Code stimmt", base64.urlsafe_b64encode(hashlib.sha256(der).digest()).decode().rstrip("=") == qr["f"])
    ok("falscher Einmalcode", c.req("POST", "/pair", {"code": "nein", "device": "x"})[0] == 403)
    st, d = c.req("POST", "/pair", {"code": qr["c"], "device": "Testhandy"})
    ok("Kopplung", st == 200 and len(d["token"]) > 30)
    ok("Einmalcode nur einmal gültig", c.req("POST", "/pair", {"code": qr["c"], "device": "y"})[0] == 403)
    stored = (TMP / "data/remote/devices.json").read_text(encoding="utf-8")
    ok("Schlüssel nicht im Klartext gespeichert", d["token"] not in stored and "Testhandy" in stored)

    c = Client(d["token"])
    st, s = c.req("GET", "/state")
    ok("Zustand", st == 200 and s["items"] == [] and not s["running"] and "mp3" in s["formats"] and len(s["models"]) == 7, s)
    ok("Start mit leerer Liste", c.req("POST", "/action/start", {}) == (409, {"error": "empty"}))
    ok("Pause ohne Lauf", c.req("POST", "/action/pause", {})[1]["error"] == "not_running")

    # Einstellungen
    ok("Einstellungen", c.req("POST", "/settings", {"rec_language": "fr", "diarize": True, "out_format": "both", "num_speakers": 2})[0] == 200)
    s = c.req("GET", "/state")[1]["settings"]
    ok("… übernommen", (s["rec_language"], s["diarize"], s["num_speakers"]) == ("fr", True, 2), s)
    ok("… auch im Fenster", gui(lambda: (w.cmb_lang.currentData(), w.chk_diar.isChecked())) == ("fr", True))
    c.req("POST", "/settings", {"rec_language": "lb"})
    ok("Luxemburgisch wählt ZLS-Modell", c.req("GET", "/state")[1]["settings"]["model"] == "lb-zls")
    c.req("POST", "/settings", {"rec_language": "de"})
    ok("ungültige Einstellung", c.req("POST", "/settings", {"model": "../x"})[0] == 400 and c.req("POST", "/settings", {"out_dir": "C:/"})[0] == 400)

    # Hochladen, Umwandeln, laufender Zugang
    ok("unbekannter Dateityp", c.up("bild.xyz")[0] == 415)
    ok("Vorabprüfung", c.req("GET", "/upload?id=probe-0001&name=bild.xyz&size=5")[1]["error"] == "unsupported_type" and c.req("GET", "/upload?id=probe-0001&name=a.mp4&size=99999999999999")[1]["error"] == "too_large" and c.req("GET", "/upload?id=probe-0001&name=a.mp4&size=5")[1] == {"done": False, "received": 0})
    ok("leere Datei", c.up("leer.mp3", b"")[0] == 400)
    ok("ungültige Sprache", c.up("a.mp3", language="xx")[1]["error"] == "bad_setting")
    st, d = c.up("Größe & Maß 100%.mp3", uid="upload-1")
    ok("Hochladen und Start", st == 200 and d["start_error"] == "", d)
    ok("Wiederholung wird nicht doppelt eingereiht", c.up("Größe & Maß 100%.mp3", uid="upload-1")[1].get("id") == d["id"])
    s = wait(c, lambda s: s["running"] and s["stage"] == "transcribing" and s["progress"] > 0.05, what="läuft")
    ok("Fortschritt", s["current"] == d["id"] and s["batch_total"] == 1 and 0 < item(s, "Größe & Maß 100%.mp3")["fraction"] < 1, s)
    c.up("Réunion.m4a", language="fr", diarize=0)
    s = c.req("GET", "/state")[1]
    ok("während des Laufs eingereiht", item(s, "Réunion.m4a")["queued"] and s["batch_total"] == 2, s)
    ok("laufenden Eintrag nicht entfernbar", c.req("POST", f"/items/{d['id']}/remove", {})[1].get("error") == "item_active")

    # Pause hält wirklich an
    ok("Pause", c.req("POST", "/action/pause", {})[0] == 200)
    a = c.req("GET", "/state")[1]
    time.sleep(1.5)
    b = c.req("GET", "/state")[1]
    ok("… steht still", a["paused"] and b["progress"] == a["progress"] and b["elapsed"] == a["elapsed"], (a["progress"], b["progress"]))
    c.req("POST", "/action/resume", {})
    s = wait(c, lambda s: not s["running"] and all(i["status"] == "done" for i in s["items"]), what="beide fertig")
    ok("beide fertig", len(s["items"]) == 2 and item(s, "Réunion.m4a")["language"] == "fr" and item(s, "Größe & Maß 100%.mp3")["speakers"] == 2, s["items"])
    ok("Start ohne Offenes", c.req("POST", "/action/start", {})[1]["error"] == "all_done")

    # Transkripte
    lib = c.req("GET", "/library")[1]["transcripts"]
    ok("Transkriptliste", [t["name"] for t in lib] == ["Réunion.m4a", "Größe & Maß 100%.mp3"] and len(lib[0]["files"]) == 2, lib)
    txt = next(f for f in lib[1]["files"] if f["name"].endswith(".txt"))
    pdf = next(f for f in lib[1]["files"] if f["name"].endswith(".pdf"))
    r, data = c.req("GET", f"/files/{txt['key']}", raw=True)
    ok("Text abrufen", data == (TMP / "out" / txt["name"]).read_bytes() and re.search("(Sprecher|Speaker) 2", data.decode()) and r.getheader("Content-Type").startswith("text/plain"))
    r, data = c.req("GET", f"/files/{pdf['key']}", raw=True, headers={"Range": "bytes=0-3"})
    ok("PDF abrufen, Teilabruf", r.status == 206 and data == b"%PDF")
    ok("fremder Schlüssel", c.req("GET", "/files/" + "0" * 32)[0] == 404 and c.req("GET", "/files/..%2Fsettings.json")[0] == 404)
    secret = TMP / "out" / "geheim.txt"
    secret.write_text("x")
    from transkriptor.remote.history import file_key
    ok("andere Dateien im Zielordner sind nicht abrufbar", c.req("GET", f"/files/{file_key(str(secret))}")[0] == 404)

    # Fortsetzen nach Abbruch
    blob = os.urandom(3_000_000)
    part = http.client.HTTPSConnection("127.0.0.1", PORT, context=ctx, timeout=20)
    part.putrequest("POST", f"/api/v1/upload?name=Lang.mp4&id=upload-9&start=0&size={len(blob)}")
    part.putheader("Authorization", "Bearer " + c.token)
    part.putheader("Content-Length", str(len(blob)))
    part.endheaders()
    part.send(blob[:1_200_000])
    time.sleep(0.4)
    part.sock.close()
    part.close()
    time.sleep(0.6)
    st, d = c.req("GET", "/upload?id=upload-9")
    got = d["received"]
    ok("Stand nach Abbruch", 0 < got <= 1_200_000 and not d["done"], d)
    ok("Lücke wird abgelehnt", c.req("POST", f"/upload?name=Lang.mp4&id=upload-9&start=0&offset={got + 1}&size={got + 1001}", bytes(1000))[1].get("error") == "bad_offset")
    st, d = c.req("POST", f"/upload?name=Lang.mp4&id=upload-9&start=0&offset={got}&size={len(blob)}", blob[got:])
    e = gui(lambda: next(e for e in w.runner.entries if e.id == d["id"]))
    ok("fortgesetzt, Datei unversehrt", st == 200 and Path(e.path).read_bytes() == blob, d)
    ok("Stand danach: fertig", c.req("GET", "/upload?id=upload-9")[1]["done"])
    ok("nicht gestartet", item(c.req("GET", "/state")[1], "Lang.mp4")["status"] == "waiting")

    # Fehler, Abbruch, Wiederholen
    c.up("ohne-ton.mp4", start=0)
    c.up("b.mp3", start=0)
    c.req("POST", "/action/start", {})
    s = wait(c, lambda s: s["running"] and s["current"] and item(s, "Lang.mp4")["status"] == "running", what="Lang läuft")
    c.req("POST", "/action/cancel_current", {})
    s = wait(c, lambda s: not s["running"], what="Rest fertig")
    ok("eine Datei abgebrochen, Rest läuft weiter", (item(s, "Lang.mp4")["status"], item(s, "ohne-ton.mp4")["error"], item(s, "b.mp3")["status"]) == ("cancelled", "no_audio", "done"), s["items"])
    c.up("absturz.mp3")
    s = wait(c, lambda s: not s["running"] and item(s, "absturz.mp3")["status"] == "error", what="Absturz")
    ok("Absturz des Arbeitsprozesses gemeldet", item(s, "absturz.mp3")["error"] == "crash")
    i = item(s, "Lang.mp4")["id"]
    c.req("POST", f"/items/{i}/retry", {})
    wait(c, lambda s: s["running"], what="Wiederholung")
    ok("alles abbrechen", c.req("POST", "/action/cancel_all", {})[0] == 200)
    s = wait(c, lambda s: not s["running"], what="abgebrochen")
    ok("… Status abgebrochen", item(s, "Lang.mp4")["status"] == "cancelled")

    # Neustart des Programms verliert nichts Unverarbeitetes
    c.up("Später.mp3", start=0, language="en")
    saved = inbox.restore()
    ok("Unverarbeitetes übersteht einen Neustart", [x["name"] for x in saved] == ["absturz.mp3", "Später.mp3"] and saved[1]["opts"] == {"rec_language": "en"} and Path(saved[1]["path"]).is_file(), saved)
    paths_before = gui(lambda: [e.path for e in w.runner.entries if e.remote])
    c.req("POST", "/action/clear_finished", {})
    s = c.req("GET", "/state")[1]
    ok("Fertige aus der Liste entfernt", [x["name"] for x in s["items"]] == ["Später.mp3"])
    ok("gesendete Aufnahmen dabei gelöscht", sum(Path(p).exists() for p in paths_before) == 1)
    ok("Transkripte bleiben abrufbar", len(c.req("GET", "/library")[1]["transcripts"]) == 3)
    st, d = c.up("..\\..\\böse:name?.mp3", start=0)
    p = gui(lambda: next(e.path for e in w.runner.entries if e.id == d["id"]))
    ok("Dateinamen werden entschärft", Path(p).resolve().is_relative_to((TMP / "data/inbox").resolve()) and ":" not in Path(p).name and "?" not in Path(p).name, p)
    victim = TMP / "wichtig.txt"
    victim.write_text("x")
    inbox.discard(victim)
    ok("nur der Eingangsordner wird gelöscht", victim.exists())

    # Wege und Geräte
    ok("Einordnung der Adressen", [netinfo.classify(a) for a in ("192.168.1.5", "100.100.1.1", "8.8.8.8", "127.0.0.1")] == ["lan", "tailscale", "other", "local"])
    hub = w.remote.hub
    ok("Internet gesperrt", not hub.route_allowed("other"))
    st, d2 = c.req("POST", "/unpair", {})
    ok("Kopplung aufheben", st == 200 and c.req("GET", "/state")[0] == 401)
    for _ in range(srv._FailCounter.LIMIT):
        Client("x").req("GET", "/state")
    ok("viele Fehlversuche werden gebremst", Client("x").req("GET", "/state")[0] == 429)
    gui(lambda: (w.cfg.update(remote_enabled=False), w.remote.apply_settings()))


def thread():
    try:
        run()
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        checks.append(("Ablauf", False))
    try:
        socket.create_connection(("127.0.0.1", PORT), 1).close()
        ok("Server aus", False)
    except OSError:
        ok("Server aus", True)
    w.remote._invoke.emit({"name": "quit", "args": {}, "event": threading.Event(), "result": None, "error": None, "dropped": False, "lock": threading.Lock()})


w.remote._do_quit = lambda: w.shutdown() or qt.quit() or {}
threading.Thread(target=thread, daemon=True).start()
qt.exec()
bad = [n for n, g in checks if not g]
print(f"{len(checks) - len(bad)}/{len(checks)} bestanden", bad or "", flush=True)
os._exit(1 if bad else 0)
