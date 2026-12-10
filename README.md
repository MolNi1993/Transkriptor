<p align="center">
  <img src="src/transkriptor/assets/icon-512.png" width="112" alt="Transkriptor icon">
</p>

<h1 align="center">Transkriptor (W01 V2)</h1>

<p align="center">
  Turn audio and video files into text locally – with timestamps, speaker detection<br>
  and TXT or PDF output. For Windows 11 (64-bit), no cloud.
</p>

<p align="center">
  <img alt="Windows 11" src="https://img.shields.io/badge/Windows%2011-64--bit-0078D4">
  <img alt="Version" src="https://img.shields.io/badge/Version-2.0.0-5b4bdb">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-2ea44f">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB">
</p>

<p align="center"><b>English</b> · <a href="README.de.md">Deutsch</a> · <a href="README.fr.md">Français</a> · <a href="README.ru.md">Русский</a> · <a href="README.zh.md">中文</a> · <a href="README.hi.md">हिन्दी</a></p>

![Main window after a transcription](docs/images/en/main.png)

## Contents

- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [User interface language](#user-interface-language)
- [Spoken languages and models](#spoken-languages-and-models)
- [Output](#output)
- [GPU acceleration (NVIDIA)](#gpu-acceleration-nvidia)
- [Privacy](#privacy)
- [Technology](#technology)
- [Run from source and build](#run-from-source-and-build)
- [Known limitations](#known-limitations)
- [License](#license)

## Features

- **Formats:** mp3, aac, m4a, wav, flac, ogg, opus, wma and mp4, mkv, webm, mov, avi, m4v, ts – no separate FFmpeg installation
- **Spoken languages:** German, French, English, Luxembourgish and automatic detection
- **Luxembourgish with a dedicated model:** the Whisper model fine-tuned by the *Zenter fir d'Lëtzebuerger Sprooch* (ZLS) is selected automatically for Luxembourgish
- **Timestamps** `[HH:MM:SS]` per section (optional)
- **Speaker detection** ("Speaker 1", "Speaker 2" …) – runs offline on the CPU, no account or access token; number of speakers automatic or fixed (2–10)
- **Output as TXT, PDF or both**; existing files are never overwritten
- **Progress bar**, status per file, log, batch processing of any number of files, drag and drop (including whole folders)
- **11 user interface languages**, German by default, switchable in the settings; Arabic and Urdu right-to-left
- **CPU or NVIDIA GPU** (e.g. RTX 3090): GPU package at the click of a button, automatic test, fallback to the CPU
- **Robust:** transcription runs in a separate process; Cancel takes effect immediately, a broken file never stops the batch
- **Offline after the first model download**, no telemetry, no log files

## Installation

1. Download `Transkriptor-W01-V2-Setup-2.0.0-x64.exe` from [**Releases**](https://github.com/MolNi1993/Transkriptor/releases).
2. Run it. It installs **for the current user, without administrator rights** to
   `%LOCALAPPDATA%\Programs\Transkriptor (W01 V2)` – with Start menu and desktop shortcuts.
3. The installer is not code-signed. Windows SmartScreen may therefore show
   "Windows protected your PC" on first launch → **More info → Run anyway**.
   The SHA-256 checksum is published next to the file.

Python, FFmpeg or other programs are **not** required – everything is included in the installer
(approx. 110 MB). The program downloads the Whisper models itself on first use.

Uninstall via *Settings → Apps* or `Deinstallieren.exe`. You will be asked whether models,
GPU package and settings should be deleted as well.

## Usage

1. Drag files into the window or click **Add …** (Ctrl+O).
2. Choose the **spoken language**, **model**, **processor** and **output**;
   optionally switch on **timestamps** and **speaker detection**.
3. Optionally choose an **output folder** (empty = next to the original file).
4. **Start transcription.** Progress bar and log show the status, a check mark marks finished files.
5. **Open output folder** shows the results.

The options you chose last are remembered.

## User interface language

Under **Settings → User interface language**. After installation the interface is **German**.
The list of available languages is **collapsed by default** and opens with a click on its header.
The change applies immediately – without restarting – and is saved.

| collapsed (default) | expanded |
|---|---|
| ![Settings, language list collapsed](docs/images/en/settings.png) | ![Settings, language list expanded](docs/images/en/settings-languages.png) |

Available: **German** (default), English, Mandarin (Simplified Chinese), Hindi, Spanish, French,
Arabic (Modern Standard), Bengali, Portuguese, Russian and Urdu. Each language is listed in its own
script, followed by its name in the currently selected language. For Arabic and Urdu the whole
window is mirrored (right-to-left):

![Arabic user interface (right-to-left)](docs/images/shared/main-ar.png)

The interface language also determines the labels in TXT and PDF ("Speaker 1", "Sprecher 1",
"Locuteur 1" …). The transcribed text stays in the language of the recording.

## Spoken languages and models

| Model | Size | Recommended for |
|---|---|---|
| `large-v3` | 3.1 GB | best quality – with GPU |
| `large-v3-turbo` | 1.6 GB | very good and much faster |
| **Lëtzebuergesch · large-v3-turbo (ZLS)** | 1.6 GB | **Luxembourgish** |
| `medium` | 1.5 GB | balanced |
| `small` | 485 MB | fast, good quality – CPU only |
| `base`, `tiny` | 145 / 75 MB | very fast, for testing |

Each model is downloaded once on first use (progress in percent) and then stays in
`%LOCALAPPDATA%\Transkriptor (W01 V2)\models`. From then on everything works offline.

**German, French and English** are recognised very well by Whisper; with "Detect automatically"
the program determines the language for each file.

**Luxembourgish** is a "small" language for standard Whisper: automatic detection often takes it
for German, and the result is closer to phonetic spelling. That is why the program automatically
selects the model of the [Zenter fir d'Lëtzebuerger Sprooch](https://huggingface.co/ZLSCompLing/Whisper-Large-V3-Turbo-Luxembourgish-fp16)
for "Luxembourgish" (fine-tuned on about 75 hours of Luxembourgish, MIT licence). In the test:

| Model | Result for "Moien, dëst ass en Test op Lëtzebuergesch. Mir kucken, ob d'Transkriptioun funktionéiert." |
|---|---|
| standard `small` | "Mujun dost asen testob lütsebojish, mei koken ob transcriptja unfunktioneyad." |
| ZLS model | "Moien, dëst ass en Test op Lëtzebuergesch. Mir koken, ob d'Transkriptioun fonctionéiert." |

The ZLS model does, however, also "Luxembourgise" German passages – for mainly German or French
recordings use `large-v3` with the matching language.

## Output

File name = name of the source file (`Meeting.mp4` → `Meeting.txt` / `Meeting.pdf`).
If the file already exists, `Meeting (2).txt` etc. is created – nothing is overwritten.

**TXT** (UTF-8) – ideal for further processing, e.g. with an AI:

```text
Transcript: Meeting.mp4
Created: 2026-12-10 18:20
Language: German (de)
Model: small · CPU
Duration: 00:00:30
Speakers: 2

[00:00:00] Speaker 1: Guten Morgen, ich möchte heute kurz über den Zeitplan für das neue Projekt sprechen.

[00:00:05] Speaker 2: Gerne.
[00:00:06] Speaker 2: Wir haben noch nicht entschieden, ob die Präsentation am Dienstag oder am Donnerstag stattfindet.
```

Without timestamps, paragraphs are formed per speaker or per pause.

**PDF** (A4) – with embedded fonts for all scripts, page numbers, speakers in bold, timestamps in
grey. Ligatures are switched off so that copied text stays exact.

<p align="center"><img src="docs/images/en/pdf.png" width="560" alt="Excerpt of a PDF output"></p>

## GPU acceleration (NVIDIA)

Without any extras everything runs on the CPU. For NVIDIA graphics cards (e.g. RTX 3090):

1. **Settings → GPU acceleration → Download GPU package.** The program downloads NVIDIA's official
   cuBLAS 12 and cuDNN 9 libraries from PyPI (one-time, approx. 1.3 GB), verifies them via SHA-256
   and extracts only the required DLLs.
2. It then tests the GPU automatically in a separate process ("Status: ready – NVIDIA GeForce RTX 3090").
3. **Processor: Automatic** then uses the GPU (float16, batched inference with 16 sections).

A current NVIDIA driver is required. If the GPU fails, the program falls back to the CPU and
reports this in the log.

## Privacy

- Processing is **entirely local**. Audio, video and texts never leave the computer.
- Network access only happens to download models (`huggingface.co`) and – on request – the GPU
  package (`pypi.org`). Telemetry is switched off.
- **No log files** are written; the log exists only in the window.
- Only the settings are stored (`%APPDATA%\Transkriptor (W01 V2)\settings.json`: interface language,
  last chosen options, output folder, result of the GPU test), plus models and GPU package in
  `%LOCALAPPDATA%\Transkriptor (W01 V2)`.
- PDF metadata contains the title and program name, but no user name.

## Technology

```mermaid
flowchart LR
    A["Audio / video<br/>mp3 · aac · mp4 · mkv · webm …"] --> B["PyAV (FFmpeg)<br/>16 kHz mono"]
    B --> C["Silero VAD<br/>speech segments"]
    C --> D["Whisper<br/>faster-whisper / CTranslate2<br/>CPU int8 · GPU float16"]
    B --> E["Speaker detection<br/>pyannote segmentation + WeSpeaker<br/>sherpa-onnx"]
    D --> F["Word ↔ speaker<br/>assignment and smoothing"]
    E --> F
    F --> G["TXT"]
    F --> H["PDF (Qt)"]
```

| Component | Implementation |
|---|---|
| Interface | Qt 6 via PySide6; native Windows 11 style; live switching of 11 languages, RTL |
| Process model | the interface starts one worker process per job; messages as JSON lines; Cancel ends the process |
| Audio | own decoder based on PyAV (includes FFmpeg), broken packets are skipped |
| Speech recognition | faster-whisper 1.2 / CTranslate2 4.9; CPU int8, GPU float16 with batched inference |
| Speaker detection | sherpa-onnx 2.0 with pyannote segmentation-3.0 and WeSpeaker ResNet34-LM; assignment per word |
| PDF | QTextDocument + QPdfWriter, embedded fonts |
| Installer | embedded Python 3.12, small C launcher (`Transkriptor.exe`), NSIS; cross-built on Linux |

Detailed technical description (process, parameters, protocol, build, tests – in German):
**[docs/TECHNIK.md](docs/TECHNIK.md)**.

### Project structure

```text
src/transkriptor/        program
  app.py                 interface (main window, settings, GPU dialog)
  worker.py              worker process (runs a job, JSON messages)
  engine.py              audio decoding, Whisper, speaker detection, line building
  export.py              TXT and PDF output
  gpu.py                 GPU package (download, check), GPU test
  i18n.py                translations of the 11 interface languages
  settings.py, paths.py  settings and storage locations
installer/               Windows build: build_windows.sh, NSIS script, C launcher
tools/                   test files, interface test, bundle check, screenshots, icon
docs/                    technology, short guide, images
```

## Run from source and build

**On Windows from source** (Python 3.12, 64-bit):

```bat
install.bat     :: creates .venv and installs requirements.txt
start.bat       :: starts the program
```

**Build the installer** (on Linux, e.g. Ubuntu 24.04):

```bash
sudo apt install nsis gcc-mingw-w64-x86-64 binutils-mingw-w64-x86-64 curl unzip
pip install huggingface-hub
bash installer/build_windows.sh        # -> dist/Transkriptor-W01-V2-Setup-2.0.0-x64.exe
pip install pefile && python tools/check_windows_bundle.py build/windows/stage
```

**Tests** (on Linux, without a display):

```bash
pip install -r requirements-dev.txt
python tools/make_test_media.py testmedia          # synthetic voices, mp3/aac/mp4/mkv/webm
python tools/gui_smoke_test.py testmedia tiny       # 72 checks incl. a real transcription run
```

## Known limitations

- **Luxembourgish** remains harder than German, French and English; recordings with frequent
  language switches (LB/FR/DE) are pulled towards Luxembourgish by the ZLS model.
- **Speaker detection** is an estimate: overlapping speech, very short interjections or similar
  voices can be assigned incorrectly. A fixed number of speakers helps.
- Whisper occasionally invents phrases in silence at the end of a recording (e.g. "Thank you.").
- The installer is **not signed** (SmartScreen notice on first launch).
- The translations into Chinese, Hindi, Spanish, Arabic, Bengali, Portuguese, Russian and Urdu were
  created with AI assistance – corrections are welcome (`src/transkriptor/i18n.py`).
- The screenshots were generated automatically on Linux (Qt style "Fusion"); on Windows 11 the
  program uses the native Windows 11 style.

## License

Publisher: [MolNi1993](https://github.com/MolNi1993) · [MIT](LICENSE). Included and downloaded
components (Whisper models, Qt, FFmpeg, sherpa-onnx, pyannote, WeSpeaker, NVIDIA libraries and
others) are under their own licences – see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
Changes: [CHANGELOG.md](CHANGELOG.md).
