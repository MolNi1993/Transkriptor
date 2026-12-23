# Third-party components

Transkriptor itself is licensed under the MIT License (see `LICENSE`). The Windows installer and the Linux
packages (AppImage, .deb) contain the components below, and some more are downloaded on demand. Each component
keeps its own license. The license texts are in the folder `licenses` and in the `*.dist-info` folders under
`python\Lib\site-packages` (Windows) or `python/lib/python3.12/site-packages` (Linux) of the installation. The
.deb installs to `/opt/transkriptor`; an AppImage can be unpacked with `--appimage-extract`.

## Included on Windows and Linux

| Component | Purpose | License |
|---|---|---|
| Python 3.12 (Windows: embeddable package; Linux: python-build-standalone) | Runtime | PSF License |
| Qt 6 / PySide6, Shiboken (The Qt Company) | User interface, PDF output | LGPL-3.0 (dynamically linked, the DLLs or .so files can be replaced) |
| FFmpeg 9.0.2, own build | Reading audio and video | LGPL-2.1-or-later, see below |
| zlib | Compressed audio/video containers | zlib License |
| PyAV | Python bindings for FFmpeg | BSD-3-Clause |
| faster-whisper (SYSTRAN) | Whisper transcription | MIT |
| CTranslate2 (OpenNMT) | Inference engine for Whisper (CPU/GPU) | MIT |
| Intel oneAPI Math Kernel Library, part of CTranslate2 | CPU computation | Intel Simplified Software License |
| oneDNN, part of CTranslate2 | CPU computation | Apache-2.0 |
| ONNX Runtime (Microsoft) | Voice activity detection, speaker detection | MIT |
| Silero VAD, part of faster-whisper | Finding the sections that contain speech | MIT |
| sherpa-onnx (k2-fsa) | Speaker detection (diarization) | Apache-2.0 |
| pyannote segmentation-3.0, ONNX export (CNRS) | Speaker segmentation | MIT |
| WeSpeaker ResNet34-LM, trained on VoxCeleb | Voice features | CC BY 4.0 (license of the VoxCeleb dataset, model by WeSpeaker) |
| cryptography (contains OpenSSL, Apache-2.0), cffi, pycparser | Certificate for remote access | Apache-2.0 or BSD-3-Clause; MIT-0; BSD-3-Clause |
| segno | QR code for pairing | BSD-3-Clause |
| NumPy | Numerics | BSD-3-Clause and others, see `numpy-*.dist-info` |
| tokenizers, huggingface_hub, hf_xet (Hugging Face) | Tokenizer, model download | Apache-2.0 |
| httpx2, httpcore2, click, fsspec, idna, protobuf | Helper libraries | BSD-3-Clause |
| anyio, filelock, h11, PyYAML, truststore | Helper libraries | MIT |
| flatbuffers, packaging | Helper libraries | Apache-2.0; Apache-2.0 or BSD-2-Clause |
| tqdm | Download progress | MPL-2.0 and MIT |
| typing_extensions | Helper library | PSF License |

### Only in the Windows installer

| Component | Purpose | License |
|---|---|---|
| Intel OpenMP runtime (`libiomp5md.dll`), part of CTranslate2 | CPU computation | Intel Simplified Software License |
| NVIDIA cuDNN loader (`cudnn64_9.dll`), part of CTranslate2 | Entry point for GPU computation | NVIDIA cuDNN Software License Agreement |
| Microsoft Visual C++ Runtime, from the PySide6 package | Runtime libraries | Microsoft Visual C++ Redistributable |

### Only in the Linux packages

| Component | Purpose | License |
|---|---|---|
| Noto Sans, Noto Sans Arabic, Bengali, Devanagari and SC (The Noto Project Authors, Adobe) | Interface and PDF files in all languages | SIL Open Font License 1.1 (`OFL-1.1.txt`) |
| libxcb, xcb-util libraries, libX11-xcb, libxkbcommon, libwayland (from AlmaLinux 9) | Fallback in case the system lacks one of them | MIT / X11 (one text per library in `licenses`) |
| libgthread, part of GLib 2.68 (from AlmaLinux 9) | Fallback in case the system lacks it | LGPL-2.1-or-later (`glib2.txt`; a separate .so file that can be replaced, source: AlmaLinux package `glib2`) |
| GNU OpenMP runtime (`libgomp`), part of CTranslate2 | CPU computation | GPL-3.0 with GCC Runtime Library Exception |
| OpenBLAS, libgfortran, libquadmath, part of NumPy | Numerics | BSD-3-Clause; GPL-3.0 with GCC Runtime Library Exception; LGPL-2.1-or-later |
| alsa-lib (`libasound`), part of sherpa-onnx | Required by the library, not used by Transkriptor | LGPL-2.1-or-later (dynamically linked, source: alsa-project.org) |
| ICU, part of Qt | Text processing | Unicode License |
| OpenSSL, SQLite, libffi, expat, bzip2, XZ Utils, mpdecimal, libuuid, zlib, part of python-build-standalone | Python standard library | Apache-2.0; public domain; MIT; MIT; bzip2; 0BSD; BSD-2-Clause; BSD-3-Clause; zlib |
| AppImage runtime (AppImage only) | Starts the AppImage | MIT, contains libfuse (LGPL-2.1), squashfuse, musl, zstd, zlib (`AppImage-runtime.txt`; source: github.com/AppImage/type2-runtime) |

### FFmpeg

The FFmpeg libraries inside the PyAV packages on PyPI contain x264 and x265, which are licensed under the
GPL. Transkriptor only reads audio and does not need them. The installer and the Linux packages therefore
contain their own FFmpeg build without any GPL parts and without video encoders. FFmpeg reports its license as
"LGPL version 2.1 or later".

- Source: FFmpeg `n9.0.2` and zlib `v1.3.1`, both unmodified. The source archive is attached to every release
  that contains the installer or the Linux packages (`ffmpeg-9.0.2-zlib-1.3.1-source.tar.gz`).
- Build: `installer/build_ffmpeg.sh` contains the complete configuration. `installer/swap_ffmpeg.py` (Windows)
  and `installer/linux/swap_ffmpeg.py` put the libraries in place.
- Replacing it: the libraries are ordinary DLLs or .so files in `site-packages/av.libs`. You can replace them
  with your own build of the same FFmpeg version.

## Downloaded on demand (not in the packages)

| Component | Source | License |
|---|---|---|
| Whisper models tiny … large-v3 (OpenAI, converted by SYSTRAN) | huggingface.co/Systran | MIT |
| Whisper large-v3-turbo (OpenAI, converted by Mobius Labs) | huggingface.co/mobiuslabsgmbh | MIT |
| Whisper Large V3 Turbo – Luxembourgish (Zenter fir d'Lëtzebuerger Sprooch) | huggingface.co/ZLSCompLing | MIT |
| NVIDIA cuBLAS 12 and, on Windows, cuDNN 9 (optional GPU package) | pypi.org (official NVIDIA packages) | NVIDIA Software License Agreement |

The GPU package is only downloaded when you ask for it, directly from PyPI, and checked with SHA-256. It is
used on your computer only and is not redistributed with Transkriptor.

## Attribution

- Speaker detection: *pyannote.audio segmentation-3.0*, © 2022 CNRS (MIT).
- Voice features: WeSpeaker model "ResNet34-LM", trained on VoxCeleb1/2 (A. Nagrani, J. S. Chung,
  A. Zisserman et al.), licensed under CC BY 4.0.
- Luxembourgish: model by the *Zenter fir d'Lëtzebuerger Sprooch (ZLS)*, MIT.
- This software uses libraries from the FFmpeg project under the LGPLv2.1.
