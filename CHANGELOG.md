# Changelog

**English** · [Deutsch](CHANGELOG.de.md)

## 3.0.0 for Linux – 2026-12-23

First version for Linux, with the same features as version 3.0.0 for Windows.

- **Two packages:** AppImage for all common distributions (glibc 2.34 or later) and .deb for Debian, Ubuntu and Linux Mint. Python, an FFmpeg
  build without GPL parts and fonts for all interface languages are included.
- **GPU package:** on Linux only cuBLAS is needed, about 0.6 GB instead of 1.3 GB.
- **Remote access:** opens ufw or firewalld at the click of a button, for your own network and Tailscale only; starts at login; prevents sleep mode
  through systemd. Networks of containers and virtual machines no longer appear in the QR code.
- X11 and Wayland, light and dark appearance of the desktop, "Open with" for audio and video files.
- The transcription process ends together with the program, even if the program crashes or is paused.
- File names that are not valid UTF-8 are processed.

## 3.0.0 – 2026-12-22

### New
- **Remote control from your phone:** the Android app [Transkriptor Remote](https://github.com/MolNi1993/Transkriptor-Remote) sends recordings to
  the PC, controls the transcription and shows the finished texts. At home directly over Wi-Fi, on the go over Tailscale. Turned off by
  default; turn it on and pair by QR code under *Settings → Remote access (Android)*. Details: [docs/REMOTE-ACCESS.md](docs/REMOTE-ACCESS.md).
- **Language selection on first start.** The setup follows the language of Windows (9 languages).
- **Pause** and resume.
- Every file has its own state: "Start transcription" only processes what is not finished yet.
- Icon in the notification area, start with Windows, protection against sleep mode.
- Starting the program a second time brings the running window to the front and hands over its files.
- Models that another program has already downloaded through Hugging Face are reused.
- More formats: amr, oga, 3gp.

### Changed
- The program is now simply called "Transkriptor". Settings, models and the GPU package of version 2 are taken over on first start; the installer
  removes version 2.
- Spoken language after installation: detect automatically.
- The height of the window follows font and scaling (the file list used to cover the buttons).

### Fixed
- **License of the bundled FFmpeg:** version 2.0.0 shipped the FFmpeg of the PyAV packages, which contains x264 and x265 (GPL), while the notices
  said LGPL. Version 3 contains its own FFmpeg build without GPL parts, with source and correct notices.
- Chinese, Hindi and Bengali use one matching Windows font instead of a mix of several; Chinese also in PDF files.
- Dark Windows theme: the heading of the open language list is readable, and PDF files keep their separator line.

## 2.0.0 – 2026-12-09

### New
- **User interface in 11 languages**; Arabic and Urdu run right-to-left.
- **Windows installer** without admin rights; Python and FFmpeg no longer have to be installed.
- New user interface based on Qt: drag and drop, status per file, keyboard shortcuts.
- **Speaker detection without an account or access token**, automatic or fixed number of speakers, assigned word by word.
- **Luxembourgish:** model of the Zenter fir d'Lëtzebuerger Sprooch (ZLS), chosen automatically.
- Model **large-v3-turbo**.
- **GPU package** at the click of a button, GPU test in its own process, batched inference on the GPU.
- PDF output for all scripts, with embedded fonts and page numbers.

### Changed
- Existing output files are never overwritten.
- The transcription runs in its own process: cancel works at once, a broken file does not stop the batch.
- No log files, no telemetry.

## 1.0 – 2026-09-24
- First version: audio and video to TXT and PDF, timestamps, optional speaker detection. Not published on GitHub.
