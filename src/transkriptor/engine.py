"""Transkriptions-Kern: Audio lesen, Whisper, Sprechererkennung, Zeilen bilden.

Dieses Modul laeuft im Arbeitsprozess (worker.py) und kennt keine Oberflaeche.
"""

import os
import io
from dataclasses import dataclass, field
from typing import Callable, List, Optional

SAMPLE_RATE = 16000

# Whisper-Modelle (CTranslate2-Format) auf Hugging Face
MODEL_REPOS = {
    "tiny": "Systran/faster-whisper-tiny",
    "base": "Systran/faster-whisper-base",
    "small": "Systran/faster-whisper-small",
    "medium": "Systran/faster-whisper-medium",
    "large-v3": "Systran/faster-whisper-large-v3",
    "large-v3-turbo": "mobiuslabsgmbh/faster-whisper-large-v3-turbo",
    # Luxemburgisch: vom Zenter fir d'Letzebuerger Sprooch (ZLS) nachtrainiert, MIT-Lizenz
    "lb-zls": "ZLSCompLing/Whisper-Large-V3-Turbo-Luxembourgish-fp16",
}
MODEL_ORDER = ["large-v3", "large-v3-turbo", "lb-zls", "medium", "small", "base", "tiny"]
MODEL_SIZES_MB = {"tiny": 75, "base": 145, "small": 485, "medium": 1530,
                  "large-v3": 3090, "large-v3-turbo": 1620, "lb-zls": 1620}
MODEL_LABELS = {"lb-zls": "Lëtzebuergesch · large-v3-turbo (ZLS)"}
MODEL_FORCED_LANGUAGE = {"lb-zls": "lb"}


def model_label(name: str) -> str:
    return MODEL_LABELS.get(name, name)
MODEL_FILES = ["config.json", "preprocessor_config.json", "model.bin",
               "tokenizer.json", "vocabulary.*"]

# Sprechererkennung (sherpa-onnx): pyannote-Segmentierung 3.0 (MIT) + WeSpeaker ResNet34-LM
# (Repository, Datei, Revision, SHA-256) – fest gepinnt
DIAR_FILES = {
    "segmentation.onnx": ("csukuangfj/sherpa-onnx-pyannote-segmentation-3-0", "model.onnx",
                          "9403a6902bb58e3d5ae8c7e77c3422de279db2e0",
                          "220ad67ca923bef2fa91f2390c786097bf305bceb5e261d4af67b38e938e1079"),
    "embedding.onnx": ("csukuangfj/speaker-embedding-models", "wespeaker_en_voxceleb_resnet34_LM.onnx",
                       "7829dca2f727a909e19d85983779c16db91a8f98",
                       "ce2c5db3fb2c438f1d58de35577c951bc27ea0d41ef74968de4a480a1a59e39b"),
}

AUDIO_EXTS = {".mp3", ".aac", ".m4a", ".wav", ".flac", ".ogg", ".oga", ".opus", ".wma", ".amr"}
VIDEO_EXTS = {".mp4", ".mkv", ".webm", ".mov", ".avi", ".m4v", ".ts", ".3gp"}
SUPPORTED_EXTS = AUDIO_EXTS | VIDEO_EXTS


class NoAudioError(Exception):
    """Die Datei enthaelt keine lesbare Tonspur."""


@dataclass
class Word:
    start: float
    end: float
    text: str


@dataclass
class Segment:
    start: float
    end: float
    text: str
    words: List[Word] = field(default_factory=list)


@dataclass
class Line:
    start: float
    end: float
    text: str
    speaker: Optional[int] = None   # 1, 2, ... (nach erstem Auftreten nummeriert)


# --------------------------------------------------------------------------- Hilfen
def fmt_ts(seconds: float) -> str:
    seconds = max(0, int(seconds or 0))
    return f"{seconds // 3600:02d}:{(seconds % 3600) // 60:02d}:{seconds % 60:02d}"


def hf_environment() -> None:
    """Keine Telemetrie, keine Symlink-Warnungen unter Windows."""
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    os.environ.setdefault("HF_HUB_DISABLE_IMPLICIT_TOKEN", "1")


_DEVNULL = io.StringIO()


def _progress_tqdm(callback: Callable[[float], None]):
    """tqdm-Klasse, die den Byte-Fortschritt von Hugging-Face-Downloads meldet."""
    from tqdm import tqdm as base

    class ProgressTqdm(base):
        def __init__(self, *args, **kwargs):
            kwargs["disable"] = False
            kwargs["file"] = _DEVNULL
            super().__init__(*args, **kwargs)

        def update(self, n=1):
            result = super().update(n)
            try:
                if self.total and self.total > 1_000_000:
                    callback(min(1.0, float(self.n) / float(self.total)))
            except Exception:
                pass
            return result

    return ProgressTqdm


# --------------------------------------------------------------------------- Modelle
def model_path(models_root: str, name: str) -> str:
    return os.path.join(models_root, MODEL_REPOS[name].replace("/", "--"))


def model_is_complete(path: str) -> bool:
    if not os.path.isdir(path):
        return False
    names = set(os.listdir(path))
    has_vocab = any(n.startswith("vocabulary.") for n in names)
    return {"config.json", "model.bin", "tokenizer.json"} <= names and has_vocab


def cached_model_path(name: str) -> Optional[str]:
    """Modell im gemeinsamen Hugging-Face-Zwischenspeicher (z. B. von einem anderen Programm geladen)."""
    root = os.environ.get("HF_HUB_CACHE") or os.path.join(
        os.environ.get("HF_HOME") or os.path.join(os.path.expanduser("~"), ".cache", "huggingface"), "hub")
    repo = os.path.join(root, "models--" + MODEL_REPOS[name].replace("/", "--"))
    try:
        with open(os.path.join(repo, "refs", "main"), encoding="ascii") as fh:
            path = os.path.join(repo, "snapshots", fh.read().strip())
        size = os.path.getsize(os.path.join(path, "model.bin"))
    except (OSError, ValueError):
        return None
    # unvollstaendige Downloads haben keine oder eine viel zu kleine model.bin
    return path if model_is_complete(path) and size > MODEL_SIZES_MB[name] * 700_000 else None


def installed_model(name: str, models_root: str) -> Optional[str]:
    path = model_path(models_root, name)
    return path if model_is_complete(path) else cached_model_path(name)


def ensure_model(name: str, models_root: str, progress: Callable[[float], None]) -> str:
    """Laedt das Modell bei Bedarf herunter (danach offline nutzbar) und gibt den Pfad zurueck."""
    if name not in MODEL_REPOS:
        raise ValueError(f"unknown model: {name}")
    found = installed_model(name, models_root)
    if found:
        return found
    path = model_path(models_root, name)
    hf_environment()
    from huggingface_hub import snapshot_download
    snapshot_download(MODEL_REPOS[name], local_dir=path, allow_patterns=MODEL_FILES,
                      tqdm_class=_progress_tqdm(progress))
    if not model_is_complete(path):
        raise RuntimeError(f"model download incomplete: {name}")
    return path


def find_diarization_models(search_dirs: List[str]) -> Optional[dict]:
    for d in search_dirs:
        files = {k: os.path.join(d, k) for k in DIAR_FILES}
        if all(os.path.isfile(p) and os.path.getsize(p) > 1_000_000 for p in files.values()):
            return files
    return None


def ensure_diarization_models(search_dirs: List[str], download_dir: str) -> dict:
    found = find_diarization_models(search_dirs)
    if found:
        return found
    hf_environment()
    import hashlib
    import shutil
    from huggingface_hub import hf_hub_download
    os.makedirs(download_dir, exist_ok=True)
    cache = os.path.join(download_dir, ".cache")
    try:
        for target, (repo, filename, revision, sha256) in DIAR_FILES.items():
            src = hf_hub_download(repo, filename, revision=revision, cache_dir=cache)
            with open(src, "rb") as fh:
                if hashlib.sha256(fh.read()).hexdigest() != sha256:
                    raise RuntimeError(f"checksum mismatch: {filename}")
            shutil.copyfile(src, os.path.join(download_dir, target))
    finally:
        shutil.rmtree(cache, ignore_errors=True)
    return {k: os.path.join(download_dir, k) for k in DIAR_FILES}


# --------------------------------------------------------------------------- Audio
def decode(path: str, on_progress: Optional[Callable[[float], None]] = None):
    """Liest beliebige Audio-/Videodateien (PyAV mit eingebautem FFmpeg) als 16-kHz-Mono-float32.

    Eigene Umsetzung statt faster_whisper.decode_audio: unabhaengig von PyAV-Versionen,
    ueberspringt defekte Pakete und meldet den Fortschritt (0..1).
    """
    import av
    import numpy as np
    try:
        container = av.open(path, mode="r")
    except Exception as exc:  # unbekanntes Format, defekte oder fehlende Datei
        raise NoAudioError(str(exc)) from exc
    chunks = []
    with container:
        if not container.streams.audio:
            raise NoAudioError("no audio stream")
        stream = container.streams.audio[0]
        stream.thread_type = "AUTO"
        resampler = av.AudioResampler(format="s16", layout="mono", rate=SAMPLE_RATE)
        total = float(container.duration) / av.time_base if container.duration else 0.0
        tb = float(stream.time_base) if stream.time_base else 0.0
        last = 0.0
        for packet in container.demux(stream):
            try:
                frames = packet.decode()
            except av.error.InvalidDataError:
                continue
            for frame in frames:
                for out in resampler.resample(frame):
                    chunks.append(out.to_ndarray().reshape(-1).copy())
            if on_progress and total and packet.pts is not None and tb:
                pos = packet.pts * tb
                if pos - last >= 5.0:
                    last = pos
                    on_progress(min(1.0, pos / total))
        for out in resampler.resample(None):
            chunks.append(out.to_ndarray().reshape(-1).copy())
    if not chunks:
        raise NoAudioError("empty audio stream")
    audio = np.concatenate(chunks).astype(np.float32) / 32768.0
    if len(audio) < SAMPLE_RATE // 10:
        raise NoAudioError("empty audio stream")
    return audio


# --------------------------------------------------------------------------- Whisper
def load_whisper(path: str, device: str, compute_type: str, cpu_threads: int):
    from faster_whisper import WhisperModel
    return WhisperModel(path, device=device, compute_type=compute_type,
                        cpu_threads=cpu_threads, num_workers=1)


def transcribe(model, audio, language: Optional[str], word_timestamps: bool, batched: bool,
               on_progress: Callable[[float], None]):
    """Gibt (Segmentliste, Info) zurueck. on_progress erhaelt die erreichte Position in Sekunden."""
    if batched:
        from faster_whisper import BatchedInferencePipeline
        pipeline = BatchedInferencePipeline(model)
        segments, info = pipeline.transcribe(
            audio, language=language, batch_size=16, beam_size=5, vad_filter=True,
            without_timestamps=False, word_timestamps=word_timestamps)
    else:
        segments, info = model.transcribe(
            audio, language=language, beam_size=5, vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 500},
            condition_on_previous_text=False, word_timestamps=word_timestamps)
    result = []
    for seg in segments:
        words = [Word(w.start, w.end, w.word) for w in (seg.words or [])]
        result.append(Segment(seg.start, seg.end, seg.text, words))
        on_progress(seg.end)
    return result, info


# --------------------------------------------------------------------------- Sprechererkennung
def diarize(audio, models: dict, num_speakers: int, threads: int,
            on_progress: Callable[[float], None]):
    """Liefert eine Liste (start, ende, sprecher_id) in Sekunden."""
    import sherpa_onnx
    config = sherpa_onnx.OfflineSpeakerDiarizationConfig(
        segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
            pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(
                model=models["segmentation.onnx"]),
            num_threads=threads),
        embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(
            model=models["embedding.onnx"], num_threads=threads),
        clustering=sherpa_onnx.FastClusteringConfig(
            num_clusters=num_speakers if num_speakers and num_speakers > 0 else -1,
            threshold=0.5),
        min_duration_on=0.3,
        min_duration_off=0.5,
    )
    if not config.validate():
        raise RuntimeError("invalid speaker diarization configuration")
    sd = sherpa_onnx.OfflineSpeakerDiarization(config)

    def callback(done, total):
        if total:
            on_progress(done / total)
        return 0

    result = sd.process(audio, callback=callback).sort_by_start_time()
    return [(r.start, r.end, r.speaker) for r in result]


def _speaker_for(start: float, end: float, turns, fallback):
    best, best_overlap = None, 0.0
    for t_start, t_end, spk in turns:
        if t_start > end:
            break
        overlap = min(end, t_end) - max(start, t_start)
        if overlap > best_overlap:
            best_overlap, best = overlap, spk
    if best is not None:
        return best
    # keine Ueberlappung: naechstgelegener Abschnitt (max. 2 s entfernt)
    mid = (start + end) / 2
    nearest, distance = None, 2.0
    for t_start, t_end, spk in turns:
        d = t_start - mid if mid < t_start else (mid - t_end if mid > t_end else 0.0)
        if d < distance:
            nearest, distance = spk, d
    return nearest if nearest is not None else fallback


_SENTENCE_END = (".", "!", "?", "…", "。", "！", "？", "؟", "۔", "।", ":", ";")


def merge_continuations(lines: List[Line], max_gap: float = 1.0) -> List[Line]:
    """Fuegt Zeilen zusammen, die Whisper mitten im Satz getrennt hat (gleicher Sprecher)."""
    merged: List[Line] = []
    for ln in lines:
        prev = merged[-1] if merged else None
        if prev is not None and prev.speaker == ln.speaker \
                and not prev.text.rstrip().endswith(_SENTENCE_END) \
                and ln.start - prev.end <= max_gap:
            prev.end = ln.end
            prev.text = f"{prev.text} {ln.text}".strip()
        else:
            merged.append(Line(ln.start, ln.end, ln.text, ln.speaker))
    return merged


def build_lines(segments: List[Segment], turns=None) -> List[Line]:
    """Ordnet Woerter Sprechern zu und bildet Zeilen (Wechsel bei Segment- oder Sprechergrenze)."""
    if turns is None:
        return merge_continuations(
            [Line(s.start, s.end, s.text.strip()) for s in segments if s.text.strip()])

    turns = sorted(turns)
    # 1) Wortliste mit Segmentindex
    items = []  # [start, end, text, seg_idx, speaker]
    for idx, seg in enumerate(segments):
        if seg.words:
            for w in seg.words:
                items.append([w.start, w.end, w.text, idx, None])
        elif seg.text.strip():
            items.append([seg.start, seg.end, " " + seg.text.strip(), idx, None])
    if not items:
        return []
    prev = turns[0][2] if turns else 0
    for it in items:
        it[4] = _speaker_for(it[0], it[1], turns, prev)
        prev = it[4]

    # 2) Glaetten: sehr kurze Einschuebe zwischen gleichem Sprecher zusammenfuehren
    runs = []
    for i, it in enumerate(items):
        if runs and runs[-1][2] == it[4]:
            runs[-1][1] = i
        else:
            runs.append([i, i, it[4]])
    for r in range(1, len(runs) - 1):
        first, last, spk = runs[r]
        n_words = last - first + 1
        duration = items[last][1] - items[first][0]
        if n_words < 3 and duration < 1.0 and runs[r - 1][2] == runs[r + 1][2]:
            for i in range(first, last + 1):
                items[i][4] = runs[r - 1][2]

    # 3) Zeilen bilden
    lines: List[Line] = []
    current = None
    for start, end, text, seg_idx, spk in items:
        if current is None or spk != current[3] or seg_idx != current[4]:
            if current is not None:
                lines.append(Line(current[0], current[1], current[2].strip(), current[3]))
            current = [start, end, text, spk, seg_idx]
        else:
            current[1] = end
            current[2] += text
    if current is not None:
        lines.append(Line(current[0], current[1], current[2].strip(), current[3]))
    lines = [ln for ln in lines if ln.text]

    # 4) Sprecher nach erstem Auftreten nummerieren
    mapping = {}
    for ln in lines:
        if ln.speaker not in mapping:
            mapping[ln.speaker] = len(mapping) + 1
        ln.speaker = mapping[ln.speaker]
    return merge_continuations(lines)
