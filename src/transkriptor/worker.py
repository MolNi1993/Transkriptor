"""Arbeitsprozess: fuehrt einen Auftrag aus und meldet sich per JSON-Zeilen ("@@{...}").

Die Oberflaeche startet diesen Prozess fuer jeden Auftrag neu. Ein Absturz in
nativen Bibliotheken (CUDA, ONNX) beendet so nie das Hauptfenster, und
"Abbrechen" beendet den Prozess sofort.

Meldungen enthalten nur Uebersetzungsschluessel; die Oberflaeche uebersetzt sie
in die jeweils eingestellte Sprache.
"""

import json
import os
import sys
import time
import traceback
import datetime as _dt

from . import engine, export, gpu, i18n, paths


class Emitter:
    def __init__(self):
        self._last_progress = 0.0

    def send(self, **data):
        out = sys.stdout
        if out is None:
            return
        out.write("@@" + json.dumps(data, ensure_ascii=True) + "\n")
        out.flush()

    def log(self, key, **args):
        self.send(t="log", key=key, args=args)

    def status(self, key, **args):
        self.send(t="status", key=key, args=args)

    def progress(self, overall, force=False):
        now = time.monotonic()
        if force or now - self._last_progress >= 0.2:
            self._last_progress = now
            self.send(t="progress", overall=round(max(0.0, min(1.0, overall)), 4))


def _lang_arg(code):
    return {"key": "lang_" + code} if code in ("de", "fr", "en", "lb") else code


def cpu_threads():
    logical = os.cpu_count() or 2
    return max(1, logical // 2) if logical >= 4 else logical


def main(job_path: str) -> int:
    em = Emitter()
    try:
        with open(job_path, "r", encoding="utf-8") as fh:
            job = json.load(fh)
    except (OSError, ValueError) as exc:
        em.send(t="fatal", error=f"job file: {exc}")
        return 2

    ui_lang = i18n.set_language(job.get("ui_lang", "de"))
    files = [f if isinstance(f, dict) else {"path": f} for f in job["files"]]
    n = len(files)
    first, total = int(job.get("first") or 0), int(job.get("total") or n)  # Zaehlung ueber den ganzen Lauf
    model_name = job["model"]
    language = job.get("language") or engine.MODEL_FORCED_LANGUAGE.get(model_name)
    diarize = bool(job.get("diarize"))
    formats = job.get("formats", ["txt", "pdf"])
    threads = cpu_threads()
    engine.hf_environment()

    device = job.get("device", "cpu")
    if device == "cuda":
        gpu.setup_dll_path()

    # ---- Modell (bei Bedarf herunterladen, dann laden)
    try:
        em.status("st_preparing")

        def dl_progress(frac):
            em.status("st_model_download", model=engine.model_label(model_name), pct=int(frac * 100))
            em.progress(frac)

        model_dir = engine.ensure_model(model_name, paths.models_dir(), dl_progress)
        em.progress(0.0, force=True)
        em.status("st_model_loading", model=engine.model_label(model_name))
        model = None
        if device == "cuda":
            try:
                model = engine.load_whisper(model_dir, "cuda", "float16", threads)
                device_label = {"key": "log_device_gpu", "args": {"name": job.get("gpu_name") or "CUDA"}}
            except Exception as exc:
                em.log("log_gpu_fallback", reason=f"{type(exc).__name__}: {exc}"[:200])
                device = "cpu"
        if model is None:
            model = engine.load_whisper(model_dir, "cpu", "int8", threads)
            device_label = {"key": "log_device_cpu", "args": {"threads": threads}}
        em.log("log_start", n=n, model=engine.model_label(model_name), device=device_label)

        diar_models = None
        if diarize:
            diar_models = engine.find_diarization_models(paths.diarization_model_dirs())
            if diar_models is None:
                em.status("st_diar_download")
                diar_models = engine.ensure_diarization_models(
                    paths.diarization_model_dirs(), os.path.join(paths.data_dir(), "diarization"))
    except Exception as exc:
        traceback.print_exc()
        em.send(t="fatal", error=f"{type(exc).__name__}: {exc}"[:500])
        return 1

    # ---- Dateien
    ok = 0
    read_w = 0.05
    tr_weight = 0.75 if diarize else 0.90
    for i, entry in enumerate(files):
        path = entry["path"]
        name = entry.get("name") or os.path.basename(path)
        name = name.encode("utf-8", "replace").decode("utf-8")  # Linux: Namen, die kein gueltiges UTF-8 sind
        base, span = i / n, 1.0 / n
        em.send(t="file_start", index=i)
        em.status("st_file", i=first + i + 1, n=total, name=name)
        em.log("st_file", i=first + i + 1, n=total, name=name)
        started = time.monotonic()
        try:
            em.status("st_reading")
            audio = engine.decode(path, lambda f, _b=base, _s=span: em.progress(_b + _s * read_w * f))
            duration = len(audio) / engine.SAMPLE_RATE
            em.log("log_duration", dur=engine.fmt_ts(duration))
            dur_txt = engine.fmt_ts(duration)

            em.status("st_transcribing", pos=engine.fmt_ts(0), dur=dur_txt)

            def on_pos(pos, _base=base, _span=span, _dur=duration, _dt=dur_txt):
                frac = min(1.0, pos / _dur) if _dur else 0.0
                em.progress(_base + _span * (read_w + tr_weight * frac))
                em.status("st_transcribing", pos=engine.fmt_ts(pos), dur=_dt)

            segments, info = engine.transcribe(
                model, audio, language, word_timestamps=diarize,
                batched=(device == "cuda"), on_progress=on_pos)
            em.log("log_lang", lang=_lang_arg(info.language), prob=int(round(info.language_probability * 100)))

            turns = None
            if diarize:
                def on_diar(frac, _base=base, _span=span):
                    em.progress(_base + _span * (read_w + tr_weight + 0.15 * frac))
                    em.status("st_diarizing", pct=int(frac * 100))
                turns = engine.diarize(audio, diar_models, int(job.get("num_speakers") or 0),
                                       min(threads, 8), on_diar)
            lines = engine.build_lines(segments, turns)
            speakers = len({ln.speaker for ln in lines}) if diarize else None
            if diarize:
                em.log("log_speakers", n=speakers)

            em.status("st_writing")
            transcript = export.Transcript(
                source_name=name, created=_dt.datetime.now(), language=info.language,
                model=engine.model_label(model_name), device_label="GPU" if device == "cuda" else "CPU",
                duration=duration, lines=lines, speakers=speakers,
                timestamps=bool(job.get("timestamps", True)))
            out_dir = entry.get("out_dir") or job.get("out_dir") or os.path.dirname(os.path.abspath(path))
            os.makedirs(out_dir, exist_ok=True)
            stem = os.path.splitext(name)[0]
            outputs = []
            if "txt" in formats:
                outputs.append(export.write_txt(transcript, export.unique_path(out_dir, stem, ".txt"), ui_lang))
            if "pdf" in formats:
                outputs.append(export.write_pdf(transcript, export.unique_path(out_dir, stem, ".pdf"), ui_lang))
            for p in outputs:
                em.log("log_saved", path=p)
            elapsed = max(0.001, time.monotonic() - started)
            em.log("log_file_done", time=engine.fmt_ts(elapsed), speed=round(duration / elapsed, 1))
            em.send(t="file_done", index=i, outputs=outputs, duration=duration, language=info.language,
                    speakers=speakers or 0)
            ok += 1
        except engine.NoAudioError as exc:
            sys.stderr.write(f"no audio: {name}: {exc}\n")
            em.log("log_file_error", name=name, error={"key": "err_no_audio"})
            em.send(t="file_error", index=i, code="no_audio")
        except Exception as exc:
            traceback.print_exc()
            text = f"{type(exc).__name__}: {exc}"[:300]
            em.log("log_file_error", name=name, error=text)
            em.send(t="file_error", index=i, code="failed", error=text)
        em.progress((i + 1) / n, force=True)

    em.send(t="done", ok=ok, total=n)
    return 0
