"""Erzeugt synthetische Testdateien (keine echten Personen) fuer Transkriptor-Tests.

Sprachsynthese: Piper (pip install piper-tts), Stimmen von huggingface.co/rhasspy/piper-voices.
Container/Codecs: ffmpeg muss im PATH liegen.

Aufruf:  python tools/make_test_media.py <zielordner>
"""

import os
import subprocess
import sys
import wave

import numpy as np
from huggingface_hub import hf_hub_download

VOICES = {
    "de_m": "de/de_DE/thorsten/medium/de_DE-thorsten-medium",
    "de_f": "de/de_DE/kerstin/medium/de_DE-kerstin-medium",
    "fr_m": "fr/fr_FR/tom/medium/fr_FR-tom-medium",
    "fr_f": "fr/fr_FR/siwis/medium/fr_FR-siwis-medium",
    "en_f": "en/en_US/lessac/medium/en_US-lessac-medium",
    "lb_f": "lb/lb_LU/marylux/medium/lb_LU-marylux-medium",
}

DIALOGUES = {
    "dialog_de": [
        ("de_m", "Guten Morgen, ich möchte heute kurz über den Zeitplan für das neue Projekt sprechen."),
        ("de_f", "Gerne. Wir haben noch nicht entschieden, ob die Präsentation am Dienstag oder am Donnerstag stattfindet."),
        ("de_m", "Ich würde den Donnerstag vorschlagen, weil der große Raum dann frei ist."),
        ("de_f", "Das klingt vernünftig. Dann trage ich das gleich ins Protokoll ein."),
        ("de_m", "Sehr gut. Gibt es sonst noch offene Punkte?"),
        ("de_f", "Ja, das Budget für die zweite Phase muss noch bis Ende Oktober geklärt werden."),
    ],
    "dialog_fr": [
        ("fr_m", "Bonjour à tous, merci d'être venus pour cette réunion."),
        ("fr_f", "Bonjour. Je voudrais d'abord présenter les résultats du dernier trimestre."),
        ("fr_m", "Très bien, nous vous écoutons."),
        ("fr_f", "Les ventes ont augmenté de douze pour cent par rapport à l'année dernière."),
    ],
    "monolog_en": [
        ("en_f", "This is a short test recording in English. The transcription should contain these two sentences."),
    ],
    "monolog_lb": [
        ("lb_f", "Moien, dëst ass en Test op Lëtzebuergesch. Mir kucken, ob d'Transkriptioun funktionéiert."),
    ],
}

RATE = 22050


def load_voice(key, cache):
    from piper import PiperVoice
    base = VOICES[key]
    onnx = hf_hub_download("rhasspy/piper-voices", base + ".onnx", cache_dir=cache)
    hf_hub_download("rhasspy/piper-voices", base + ".onnx.json", cache_dir=cache)
    return PiperVoice.load(onnx)


def synth(voice, text):
    chunks, rate = [], None
    for chunk in voice.synthesize(text):
        chunks.append(np.frombuffer(chunk.audio_int16_bytes, dtype=np.int16))
        rate = chunk.sample_rate
    audio = np.concatenate(chunks).astype(np.float32)
    if rate != RATE:
        x_old = np.linspace(0, 1, len(audio), endpoint=False)
        x_new = np.linspace(0, 1, int(len(audio) * RATE / rate), endpoint=False)
        audio = np.interp(x_new, x_old, audio)
    return audio.astype(np.int16)


def write_wav(path, samples):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(samples.tobytes())


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    cache = os.path.join(out_dir, ".voices")
    voices = {}
    pause = np.zeros(int(RATE * 0.7), dtype=np.int16)
    for name, turns in DIALOGUES.items():
        parts = [pause]
        for key, text in turns:
            if key not in voices:
                voices[key] = load_voice(key, cache)
            parts += [synth(voices[key], text), pause]
        wav = os.path.join(out_dir, name + ".wav")
        write_wav(wav, np.concatenate(parts))
        print("wav", wav)

    d = lambda n: os.path.join(out_dir, n)
    src = d("dialog_de.wav")
    ffmpeg("-i", src, "-c:a", "libmp3lame", "-b:a", "128k", d("dialog_de.mp3"))
    ffmpeg("-i", src, "-c:a", "aac", "-b:a", "128k", "-f", "adts", d("dialog_de.aac"))
    ffmpeg("-f", "lavfi", "-i", "color=c=black:s=320x240:r=10", "-i", src, "-shortest",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", d("dialog_de.mp4"))
    ffmpeg("-f", "lavfi", "-i", "color=c=navy:s=320x240:r=10", "-i", src, "-shortest",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "libopus", d("dialog_de.mkv"))
    ffmpeg("-f", "lavfi", "-i", "color=c=gray:s=320x240:r=10", "-i", src, "-shortest",
           "-c:v", "libvpx-vp9", "-b:v", "100k", "-c:a", "libopus", d("dialog_de.webm"))
    ffmpeg("-i", d("dialog_fr.wav"), "-c:a", "libmp3lame", "-b:a", "128k", d("dialog_fr.mp3"))
    ffmpeg("-i", d("monolog_en.wav"), "-c:a", "aac", "-b:a", "128k", d("monolog_en.m4a"))
    ffmpeg("-i", d("monolog_lb.wav"), "-c:a", "libmp3lame", "-b:a", "128k", d("monolog_lb.mp3"))
    ffmpeg("-f", "lavfi", "-i", "color=c=black:s=160x120:r=5", "-t", "2", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", d("video_ohne_ton.mp4"))
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "testmedia")
