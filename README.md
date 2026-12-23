<p align="center">
  <img src="docs/icon.png" width="112" alt="Transkriptor app icon">
</p>

<h1 align="center">Transkriptor</h1>

<p align="center">
  <b>Turn audio and video into text – locally on Windows 11 and Linux, with Whisper on your CPU or NVIDIA GPU</b><br>
  timestamps · speaker detection · TXT and PDF · Luxembourgish · 11 UI languages · Android remote control · no cloud
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-blue"></a>
  <img alt="Windows 11 x64" src="https://img.shields.io/badge/Windows-11%20x64-0078D4">
  <img alt="Linux x86_64" src="https://img.shields.io/badge/Linux-x86__64-FCC624">
  <a href="../../releases/latest"><img alt="Version 3.0.0" src="https://img.shields.io/badge/Version-3.0.0-success"></a>
  <img alt="Internet: model download only" src="https://img.shields.io/badge/Internet-model%20download%20only-lightgrey">
</p>

<p align="center">
  <b>English</b> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh.md">中文</a> ·
  <a href="README.hi.md">हिन्दी</a>
</p>

---

Transkriptor turns recordings into text: meetings, interviews, lectures, voice notes, videos. Everything is computed **on your own
computer**. There is no cloud, no account and no telemetry. Internet access is only needed to download a speech model once.

The result is a TXT or PDF file, with timestamps and separate speakers if you like. The plain TXT layout is well suited for further
processing, for example with an AI assistant.

**Download:** [Windows installer](../../releases/latest) · [Linux: AppImage and .deb](../../releases/tag/v3.0.0-linux). Requires Windows 11 (64-bit) or a 64-bit Linux
distribution from 2022 or later; an NVIDIA GPU is optional.

## Screenshots

![Main window after a batch](docs/images/en/main.png)

| Transcription in progress | PDF output |
|---|---|
| ![Transcription in progress](docs/images/en/running.png) | ![PDF output](docs/images/en/pdf.png) |

| Remote access from the phone | Language selection on first start |
|---|---|
| ![Remote access from the phone](docs/images/en/remote.png) | ![Language selection on first start](docs/images/en/first-start.png) |

| Settings | Settings: list of languages |
|---|---|
| ![Settings](docs/images/en/settings.png) | ![Settings: list of languages](docs/images/en/settings-languages.png) |

| Linux: main window | Linux: remote access |
|---|---|
| ![Linux: main window](docs/images/en/linux.png) | ![Linux: remote access](docs/images/en/linux-remote.png) |

> `tools/screenshots.py` takes these pictures straight from the user interface (on Windows 11, the last two on Linux), with invented sample files,
> paths, times and addresses.

## Contents

- [Features](#features)
- [Performance](#performance)
- [Installation](#installation)
- [Usage](#usage)
- [Spoken languages and models](#spoken-languages-and-models)
- [Output](#output)
- [GPU acceleration](#gpu-acceleration)
- [Remote control from your phone](#remote-control-from-your-phone)
- [Privacy](#privacy)
- [Technology](#technology)
- [Building from source](#building-from-source)
- [Project structure](#project-structure)
- [License and third-party components](#license-and-third-party-components)
- [Known limitations](#known-limitations)

## Features

- **Input:** mp3, aac, m4a, wav, flac, ogg, opus, wma, amr and mp4, mkv, webm, mov, avi, m4v, ts, 3gp; single files, whole folders, drag and drop
- **Spoken languages:** German, French, English, Luxembourgish and automatic detection
- **Luxembourgish with its own model** from the *Zenter fir d'Lëtzebuerger Sprooch* (ZLS), chosen automatically
- **Timestamps** `[HH:MM:SS]` per section, optional
- **Speaker detection** ("Speaker 1", "Speaker 2" …) without an account or access token; number of speakers automatic or fixed (2–10)
- **Output** as TXT, PDF or both; existing files are never overwritten
- **Queue:** a state for every file, pause and resume, cancel; one broken file does not stop the others
- **CPU or NVIDIA GPU:** GPU package at the click of a button, automatic test, falls back to the CPU
- **Remote control:** send recordings from an Android phone and read the finished texts there
- **11 user-interface languages,** chosen on first start; Arabic and Urdu run right-to-left
- **Offline** after the first model download, no log files

## Performance

Measured with the installed program on Windows 11: a recording of 10 minutes and 10 seconds, two speakers, timestamps and speaker detection on.

| Model and hardware | Total time | of which transcription |
|---|---|---|
| `large-v3` on an NVIDIA GeForce RTX 3090 | 1 min 36 s | 44 s |
| `small` on a 12-core processor, without a GPU | 2 min 51 s | 2 min |

Loading the model adds a few seconds per run. Speaker detection always runs on the CPU.

## Installation

### Windows

1. Download **`Transkriptor-v3.0.0-Setup.exe`** from the [Releases page](../../releases/latest) and run it.
2. It installs for the current user, without admin rights, to `%LOCALAPPDATA%\Programs\Transkriptor` and adds a Start-menu and a desktop
   shortcut. The setup speaks the language of your Windows (9 languages, otherwise English).
3. On first start, choose the language of the user interface.

Python, FFmpeg and everything else is included. The installer is not code-signed, so Windows SmartScreen may show "Windows protected your
PC": *More info → Run anyway*. SHA-256 checksums are in `SHA256SUMS.txt` in the release.

**Upgrading from version 2:** the installer removes version 2. Settings, models and the GPU package are taken over on first start.

Uninstall under *Windows Settings → Apps*. You are asked whether models and settings should be deleted as well.

### Linux

| Distribution | File from the [Linux release](../../releases/tag/v3.0.0-linux) |
|---|---|
| Debian 12, Ubuntu 22.04, Linux Mint 21 or later | `transkriptor_3.0.0_amd64.deb` |
| Fedora, openSUSE, Arch and others (glibc 2.34 or later) | `Transkriptor-v3.0.0-linux-x86_64.AppImage` |

**.deb:** install with `sudo apt install ./transkriptor_3.0.0_amd64.deb`, uninstall with `sudo apt remove transkriptor`.

**AppImage:** make the file executable and start it, no installation needed:

```bash
chmod +x Transkriptor-v3.0.0-linux-x86_64.AppImage
./Transkriptor-v3.0.0-linux-x86_64.AppImage
./Transkriptor-v3.0.0-linux-x86_64.AppImage --add-to-menu    # optional: entry in the application menu
```

Python, FFmpeg and fonts for all interface languages are included. After uninstalling, models and settings stay in
`~/.local/share/transkriptor` and `~/.config/transkriptor` until you delete these folders.

## Usage

1. Drag files into the window or click **Add …**.
2. Choose spoken language, model and output, and turn on timestamps and speaker detection if you want them.
3. Choose an output folder, or leave it empty to save next to the original files.
4. Click **Start transcription**. The progress bar and the log show what is happening; finished files get a check mark.

The options you chose last are remembered. You can change the interface language at any time under *Settings → User interface language*; the
change applies at once. It also sets the labels in the output ("Speaker 1", "Locuteur 1" …); the transcribed text stays in the language of the
recording.

## Spoken languages and models

| Model | Size | Good for |
|---|---|---|
| `large-v3` | 3.1 GB | best quality, with a GPU |
| `large-v3-turbo` | 1.6 GB | very good and much faster |
| Lëtzebuergesch · `large-v3-turbo` (ZLS) | 1.6 GB | Luxembourgish |
| `medium` | 1.5 GB | balanced |
| `small` | 485 MB | good quality without a GPU |
| `base`, `tiny` | 145 / 75 MB | trying things out |

Each model is downloaded once on first use to `%LOCALAPPDATA%\Transkriptor\models` (Windows) or `~/.local/share/transkriptor/models` (Linux). Models
that another program has already downloaded through Hugging Face are reused.

Standard Whisper handles **Luxembourgish** poorly: it often takes it for German and spells it phonetically. That is why Transkriptor switches to
the model fine-tuned by the [ZLS](https://huggingface.co/ZLSCompLing/Whisper-Large-V3-Turbo-Luxembourgish-fp16) as soon as you choose
Luxembourgish:

| Model | Result for "Moien, dëst ass en Test op Lëtzebuergesch. Mir kucken, ob d'Transkriptioun funktionéiert." |
|---|---|
| standard `small` | "Mujun dost asen testob lütsebojish, mei koken ob transcriptja unfunktioneyad." |
| ZLS | "Moien, dëst ass en Test op Lëtzebuergesch. Mir koken, ob d'Transkriptioun fonctionéiert." |

For recordings that are mainly German or French, use `large-v3` with that language instead.

## Output

`Meeting.mp4` becomes `Meeting.txt` and/or `Meeting.pdf`. If a file of that name exists, the new one is called `Meeting (2).txt`.

```text
Transcript: Meeting.mp4
Created: 2026-12-22 14:30
Language: English (en)
Model: large-v3 · GPU
Duration: 00:00:40
Speakers: 2

[00:00:00] Speaker 1: Good morning, I would like to talk briefly about the schedule for the new project.

[00:00:06] Speaker 2: Sure. We haven’t decided yet whether the presentation is on Tuesday or on Thursday.
```

TXT files are UTF-8. PDF files are A4 with embedded fonts for all scripts and page numbers; ligatures are off, so copied text stays exact.

## GPU acceleration

Everything runs on the CPU out of the box. For an NVIDIA card:

1. *Settings → GPU acceleration → Download GPU package*. Transkriptor downloads NVIDIA's cuBLAS 12 and cuDNN 9 from PyPI (once, about 1.3 GB;
   on Linux only cuBLAS, about 0.6 GB) and checks them with SHA-256.
2. It then tests the GPU in a separate process and shows "Status: ready – …".
3. With *Processor: Automatic* the GPU is used from then on.

A current NVIDIA driver is required. If the GPU fails, the CPU takes over and the log says so.

## Remote control from your phone

The Android app [Transkriptor Remote](https://github.com/MolNi1993/Transkriptor-Remote) sends recordings from the voice recorder, the gallery or
WhatsApp to your PC, controls the transcription and shows the finished texts. At home it connects directly over Wi-Fi, on the go over
Tailscale, without port forwarding.

1. Open *Settings → Remote access (Android)* on the PC and tick *Turn on remote access*.
2. Click *Allow through Windows Firewall* and confirm the Windows prompt. On Linux the button is called *Allow through the firewall* and appears
   when ufw or firewalld is active.
3. Click *Show QR code* and scan the code in the app.

Remote access is off by default, encrypted and limited to paired devices. Details: [docs/REMOTE-ACCESS.md](docs/REMOTE-ACCESS.md).

## Privacy

- Audio, video and texts are processed on your computer only.
- Transkriptor goes online only to download models (`huggingface.co`) and, if you ask for it, the GPU package (`pypi.org`). Telemetry of
  the libraries is switched off.
- No log files are written; the log exists only in the window.
- Stored are the settings (`%APPDATA%\Transkriptor`, on Linux `~/.config/transkriptor`) and, in `%LOCALAPPDATA%\Transkriptor` or
  `~/.local/share/transkriptor`, models, GPU package and the data for remote access.
- PDF metadata contains the title and the program name, but no user name.

## Technology

```mermaid
flowchart LR
    A["Audio / video"] --> B["PyAV + FFmpeg<br/>16 kHz mono"]
    B --> C["Silero VAD<br/>speech sections"]
    C --> D["Whisper<br/>faster-whisper / CTranslate2<br/>CPU int8 · GPU float16"]
    B --> E["Speaker detection<br/>pyannote + WeSpeaker<br/>sherpa-onnx"]
    D --> F["Word ↔ speaker<br/>assignment"]
    E --> F
    F --> G["TXT · PDF"]
```

| Part | Implementation |
|---|---|
| User interface | Qt 6 (PySide6), native Windows 11 style, on Linux X11 and Wayland, languages switch without a restart |
| Processes | the transcription runs in its own process; messages as JSON lines; pause suspends the process, cancel ends it |
| Reading audio | PyAV with a slim FFmpeg build of its own; damaged packets are skipped |
| Speech recognition | faster-whisper 1.2 / CTranslate2 4.9, batched inference on the GPU |
| Speaker detection | sherpa-onnx 2.0 with pyannote segmentation-3.0 and WeSpeaker ResNet34-LM, assigned word by word |
| Remote access | HTTPS server based on the Python standard library, pinned certificate, QR-code pairing |
| Windows installer | embedded Python 3.12, small C launcher, NSIS; cross-built on Linux |
| Linux packages | standalone Python 3.12, AppImage and .deb from the same files, built in a container with glibc 2.34 |

In detail (German): [docs/TECHNIK.md](docs/TECHNIK.md).

## Building from source

**Run on Windows** (Python 3.12, 64-bit):

```bat
install.bat     :: creates .venv and installs requirements.txt
start.bat       :: starts the program
```

**Run on Linux** (Python 3.12 or later):

```bash
./install.sh    # creates .venv and installs requirements.txt
./start.sh      # starts the program
```

**Build the Windows installer** on Linux, for example Ubuntu 24.04:

```bash
sudo apt install nsis gcc-mingw-w64-x86-64 binutils-mingw-w64-x86-64 curl unzip git make nasm
pip install huggingface-hub pefile
installer/build_windows.sh       # -> dist/Transkriptor-v3.0.0-Setup.exe
python tools/check_windows_bundle.py build/windows/stage
```

**Build the Linux packages** (needs only Docker or Podman):

```bash
installer/build_linux.sh         # -> dist/*.AppImage and dist/*.deb
```

The first run of each build also compiles FFmpeg (about 10 minutes on two cores).

**Tests** on Linux, without a display:

```bash
pip install -r requirements-dev.txt
python tools/make_test_media.py testmedia        # synthetic voices in mp3, aac, mp4, mkv, webm
python tools/gui_smoke_test.py testmedia tiny    # user interface with a real transcription
python tools/remote_test.py                      # remote access from the outside
python tools/linux_test.py transkriptor testmedia  # installed Linux package
```

## Project structure

```text
src/transkriptor/        program
  app.py                 main window, settings, first start
  runner.py              queue, start, pause and cancel of the worker process
  worker.py              worker process
  engine.py              reading audio, Whisper, speaker detection
  export.py              TXT and PDF
  gpu.py                 GPU package and GPU test
  i18n.py                texts in 11 languages
  linux.py               Linux: start, fonts, application menu
  remote/                remote access: HTTPS server, pairing, inbox, Windows and Linux settings
installer/               Windows build, FFmpeg build, NSIS script, launcher
  linux/                 Linux build: container, AppImage, .deb
tools/                   tests, screenshots, test recordings
docs/                    technical description, remote access, images
licenses/                license texts of bundled libraries
```

## License and third-party components

Transkriptor is free software under the [MIT License](LICENSE). Models, Qt, FFmpeg, NVIDIA libraries and other components keep their own
licenses, see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The bundled FFmpeg is an LGPL build without GPL parts; its source is attached to
the release. Changes: [CHANGELOG.md](CHANGELOG.md).

## Known limitations

- Luxembourgish remains harder than German, French and English. The ZLS model pulls recordings that switch between languages towards Luxembourgish.
- Speaker detection is an estimate. Overlapping speech, short interjections or similar voices can be assigned incorrectly; a fixed number of
  speakers helps.
- Whisper sometimes invents a phrase in silence at the end of a recording ("Thank you.").
- The translations of the interface were created with AI. Corrections are welcome (`src/transkriptor/i18n.py`).
- Not tested on Windows 10.
- Linux: GPU acceleration has not been tried on an NVIDIA card yet. The built-in GPU test decides; if it fails, the CPU does the work.
- Linux: GNOME shows the icon in the notification area only with the *AppIndicator* extension (Ubuntu includes it).
