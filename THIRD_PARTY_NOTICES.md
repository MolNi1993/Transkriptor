# Drittanbieter-Komponenten / Third-party components

Transkriptor (W01 V2) steht unter der MIT-Lizenz (siehe `LICENSE`). Der Windows-Installer
enthält bzw. lädt bei Bedarf die folgenden Komponenten. Deren Lizenzen gelten jeweils für
die betreffende Komponente.

## Im Installer enthalten

| Komponente | Zweck | Lizenz |
|---|---|---|
| Python 3.12 (embeddable) | Laufzeitumgebung | PSF License |
| faster-whisper (SYSTRAN) | Whisper-Transkription | MIT |
| CTranslate2 (OpenNMT) | Rechenkern für Whisper (CPU/GPU) | MIT |
| PyAV (enthält FFmpeg-Bibliotheken) | Audio/Video lesen | BSD-3-Clause; FFmpeg: LGPL-2.1-or-later |
| ONNX Runtime (Microsoft) | Sprachaktivitätserkennung (Silero VAD) | MIT |
| Silero VAD (in faster-whisper) | Erkennung von Sprachabschnitten | MIT |
| sherpa-onnx (k2-fsa) | Sprechererkennung (Diarisierung) | Apache-2.0 |
| pyannote segmentation-3.0, ONNX-Export (CNRS) | Sprecher-Segmentierung | MIT |
| WeSpeaker ResNet34-LM, trainiert auf VoxCeleb | Stimm-Merkmale | CC BY 4.0 (Lizenz des VoxCeleb-Datensatzes, Modell von WeSpeaker) |
| Qt 6 / PySide6 (The Qt Company) | Benutzeroberfläche, PDF-Ausgabe | LGPL-3.0 (dynamisch gebunden, DLLs austauschbar) |
| NumPy | Numerik | BSD-3-Clause |
| tokenizers, huggingface_hub (Hugging Face) | Tokenizer, Modell-Download | Apache-2.0 |
| tqdm | Fortschrittsmeldungen | MPL-2.0 / MIT |
| Microsoft Visual C++ Runtime (aus dem PySide6-Paket) | Laufzeitbibliotheken | Microsoft Visual C++ Redistributable |

## Bei Bedarf heruntergeladen (nicht im Installer)

| Komponente | Quelle | Lizenz |
|---|---|---|
| Whisper-Modelle tiny … large-v3 (OpenAI, konvertiert von SYSTRAN) | huggingface.co/Systran | MIT |
| Whisper large-v3-turbo (OpenAI, konvertiert von Mobius Labs) | huggingface.co/mobiuslabsgmbh | MIT |
| Whisper Large V3 Turbo – Luxembourgish (Zenter fir d'Lëtzebuerger Sprooch) | huggingface.co/ZLSCompLing | MIT |
| NVIDIA cuBLAS 12 und cuDNN 9 (optionales GPU-Paket) | pypi.org (offizielle NVIDIA-Pakete) | NVIDIA Software License Agreement |

Das GPU-Paket wird nur auf ausdrücklichen Wunsch direkt von PyPI geladen, per SHA-256 geprüft
und ausschließlich lokal verwendet; es wird nicht mit Transkriptor weiterverteilt.

## Namensnennung

- Sprechererkennung: *pyannote.audio segmentation-3.0* © 2022 CNRS (MIT).
- Stimm-Merkmale: WeSpeaker-Modell „ResNet34-LM“, trainiert auf VoxCeleb1/2
  (A. Nagrani, J. S. Chung, A. Zisserman u. a.), lizenziert unter CC BY 4.0.
- Luxemburgisch: Modell des *Zenter fir d'Lëtzebuerger Sprooch (ZLS)*, MIT.
