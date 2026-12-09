<p align="center">
  <img src="src/transkriptor/assets/icon-512.png" width="112" alt="Transkriptor icon">
</p>

<h1 align="center">Transkriptor (W01 V2)</h1>

<p align="center">
  Turn audio and video files into text locally – with timestamps, speaker detection<br>
  and TXT or PDF output. For Windows 11 (64-bit), no cloud.
</p>

<p align="center"><a href="README.md">Deutsch</a> · <b>English</b></p>

![Main window after a transcription (German UI)](docs/images/hauptfenster.png)

## Features

- **Formats:** mp3, aac, m4a, wav, flac, ogg, opus, wma and mp4, mkv, webm, mov, avi, m4v, ts – no separate FFmpeg needed
- **Spoken languages:** German, French, English, Luxembourgish and automatic detection
- **Luxembourgish model:** the Whisper model fine-tuned by the *Zenter fir d'Lëtzebuerger Sprooch* (ZLS) is selected automatically for Luxembourgish
- **Timestamps** `[HH:MM:SS]` per section (optional)
- **Speaker detection** ("Speaker 1", "Speaker 2" …) – offline on the CPU, no account or access token; automatic or fixed count (2–10)
- **TXT, PDF or both**; existing files are never overwritten
- **Progress bar**, per-file status, log, batch processing, drag and drop (including folders)
- **11 user interface languages**, German by default, switchable in Settings; Arabic and Urdu right-to-left
- **CPU or NVIDIA GPU** (e.g. RTX 3090): one-click GPU package, automatic test, CPU fallback
- **Robust:** transcription runs in a separate process; Cancel is immediate, a broken file never stops the batch
- **Offline after the first model download**, no telemetry, no log files

## Installation

1. Download `Transkriptor-W01-V2-Setup-2.0.0-x64.exe` from [**Releases**](../../releases).
2. Run it. It installs **per user without admin rights** to `%LOCALAPPDATA%\Programs\Transkriptor (W01 V2)`.
3. The installer is not code-signed, so SmartScreen may warn on first launch → **More info → Run anyway**.
   The SHA-256 checksum is published next to the file.

No Python or FFmpeg installation is required (installer approx. 110 MB). Whisper models are downloaded on first use.

## User interface language

**Settings → User interface language.** The UI is **German** after installation. The list of available
languages is **collapsed by default** and opens with a click on its header; changes apply immediately.

Available: German (default), English, Mandarin (Simplified Chinese), Hindi, Spanish, French,
Arabic (Modern Standard), Bengali, Portuguese, Russian, Urdu. Arabic and Urdu mirror the whole window.

| Arabic (right-to-left) | English |
|---|---|
| ![Arabic UI](docs/images/hauptfenster-ar.png) | ![English UI](docs/images/hauptfenster-en.png) |

## Models

| Model | Size | Recommended for |
|---|---|---|
| `large-v3` | 3.1 GB | best quality – with GPU |
| `large-v3-turbo` | 1.6 GB | very good and much faster |
| **Lëtzebuergesch · large-v3-turbo (ZLS)** | 1.6 GB | **Luxembourgish** |
| `medium` | 1.5 GB | balanced |
| `small` | 485 MB | fast, good quality – CPU only |
| `base`, `tiny` | 145 / 75 MB | very fast, testing |

## GPU acceleration

**Settings → GPU acceleration → Download GPU package** fetches NVIDIA cuBLAS 12 and cuDNN 9 from PyPI
(approx. 1.3 GB, SHA-256 verified), then tests the GPU in a separate process. With
**Processor: Automatic** the GPU is used (float16, batched inference).

## Privacy

Everything runs locally. Network access is limited to downloading models (`huggingface.co`) and,
on request, the GPU package (`pypi.org`). No telemetry, no log files.

## Technical details

See **[docs/TECHNIK.md](docs/TECHNIK.md)** (German) for the architecture, worker protocol,
parameters, build and test procedures. Build the installer on Linux with `installer/build_windows.sh`.

## Known limitations

- Luxembourgish remains harder than German, French and English; code-switching recordings are pulled towards Luxembourgish by the ZLS model.
- Speaker detection is an estimate; overlapping speech and similar voices may be mixed up.
- Whisper occasionally invents phrases in trailing silence.
- The installer is unsigned.
- Translations other than German, English and French were created with AI assistance – corrections welcome.
- Screenshots were generated automatically on Linux (Qt "Fusion" style); on Windows 11 the app uses the native style.

## License

Publisher: [dddddeerfs](https://github.com/dddddeerfs) · [MIT](LICENSE). Third-party components keep their own licenses – see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
