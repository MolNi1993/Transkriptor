"""Attrappe des Arbeitsprozesses für Tests des Fernzugriffs: gleiche Meldungen, echte Ausgabedateien, kein Modell.

Aufruf: python tools/fake_worker.py <auftrag.json> [sekunden je Datei]
Dateinamen steuern das Ergebnis: „ohne-ton…“ meldet eine fehlende Tonspur, „absturz…“ beendet den Prozess hart.
"""
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from transkriptor import export, i18n  # noqa: E402
from transkriptor.engine import Line, fmt_ts  # noqa: E402
from transkriptor.worker import Emitter  # noqa: E402

TEXTS = {
    "de": ["Guten Morgen zusammen, schön, dass alle da sind.", "Danke. Ich habe die Zahlen für das vierte Quartal mitgebracht.",
           "Dann fangen wir gleich damit an.", "Der Umsatz ist gegenüber dem Vorjahr um acht Prozent gestiegen.",
           "Woran liegt das vor allem?", "Vor allem am neuen Angebot für kleine Betriebe.", "Gut, das halten wir so im Protokoll fest.",
           "Gibt es schon einen Termin für die nächste Besprechung?", "Ich schlage den 14. Januar um zehn Uhr vor.", "Das passt mir gut.",
           "Dann verschicke ich heute noch die Einladung.", "Bitte denk auch an die Unterlagen für die Buchhaltung.",
           "Die liegen schon im gemeinsamen Ordner.", "Perfekt, dann sind wir für heute fertig."],
    "fr": ["Bonjour à tous, merci d’être là.", "Merci. J’ai apporté les chiffres du quatrième trimestre.", "Alors commençons par là.",
           "Le chiffre d’affaires a augmenté de huit pour cent par rapport à l’an dernier.", "À quoi cela est-il surtout dû ?",
           "Surtout à la nouvelle offre pour les petites entreprises.", "Bien, notons-le dans le compte rendu.",
           "Y a-t-il déjà une date pour la prochaine réunion ?", "Je propose le 14 janvier à dix heures.", "Cela me convient bien.",
           "Alors j’envoie l’invitation dès aujourd’hui.", "Pensez aussi aux documents pour la comptabilité.",
           "Ils sont déjà dans le dossier commun.", "Parfait, nous avons donc terminé pour aujourd’hui."],
    "en": ["Good morning everyone, nice to see you all.", "Thank you. I have brought the figures for the fourth quarter.",
           "Then let’s start with those.", "Revenue is up eight percent compared with last year.", "What is the main reason for that?",
           "Mainly the new offer for small businesses.", "Good, let’s put that in the minutes.",
           "Do we have a date for the next meeting yet?", "I suggest January 14 at ten o’clock.", "That works well for me.",
           "Then I’ll send out the invitation today.", "Please remember the documents for accounting as well.",
           "They are already in the shared folder.", "Perfect, then we’re done for today."],
    "lb": ["Moien alleguer, schéin datt Dir do sidd.", "Haut schwätze mir iwwer de Projet."],
}


def main() -> int:
    job = json.load(open(sys.argv[1], encoding="utf-8"))
    seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
    em, files = Emitter(), job["files"]
    i18n.set_language(job["ui_lang"])
    lang = job["language"] or os.environ.get("TRANSKRIPTOR_DEMO_LANG", "de")
    em.status("st_preparing")
    em.status("st_model_loading", model=job["model"])
    time.sleep(seconds / 6)
    for i, f in enumerate(files):
        em.send(t="file_start", index=i)
        em.status("st_file", i=job["first"] + i + 1, n=job["total"], name=f["name"])
        if f["name"].startswith("absturz"):
            os._exit(3)
        if f["name"].startswith("ohne-ton"):
            em.log("log_file_error", name=f["name"], error={"key": "err_no_audio"})
            em.send(t="file_error", index=i, code="no_audio")
            continue
        for step in range(40):
            time.sleep(seconds / 40)
            em.status("st_transcribing", pos=fmt_ts(step * 9), dur=fmt_ts(360))
            em.progress((i + 0.05 + 0.95 * step / 40) / len(files), force=True)
        sentences = (TEXTS.get(lang, TEXTS["en"]) * 23)[:45]
        lines = [Line(k * 8.0, k * 8.0 + 6, s, (k % 2 + 1) if job["diarize"] else None) for k, s in enumerate(sentences)]
        t = export.Transcript(f["name"], dt.datetime.now(), lang, job["model"], "CPU", 360.0, lines, 2 if job["diarize"] else None, job["timestamps"])
        os.makedirs(f["out_dir"], exist_ok=True)
        stem, out = os.path.splitext(f["name"])[0], []
        for ext, write in (("txt", export.write_txt), ("pdf", export.write_pdf)):
            if ext in job["formats"]:
                out.append(write(t, export.unique_path(f["out_dir"], stem, "." + ext), job["ui_lang"]))
        em.send(t="file_done", index=i, outputs=out, duration=360.0, language=lang, speakers=t.speakers or 0)
        em.progress((i + 1) / len(files), force=True)
    em.send(t="done", ok=len(files), total=len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
