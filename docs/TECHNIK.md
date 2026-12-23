# Technische Beschreibung – Transkriptor

Version 3.0.0 · Herausgeber: MolNi1993 · Name, Ordner und Kennung der Ausgabe: `EDITION` in `src/transkriptor/__init__.py`.
Der Fernzugriff ist in [FERNZUGRIFF.md](FERNZUGRIFF.md) beschrieben.

## 1. Architektur

Das Programm besteht aus drei Prozessarten:

| Prozess | Start | Aufgabe |
|---|---|---|
| **Oberfläche** | Windows: `Transkriptor.exe` (C-Starter, lädt das eingebettete Python und führt `-m transkriptor` aus); Linux: Shell-Starter `transkriptor` | Fenster, Einstellungen, Warteschlange, Server für den Fernzugriff, GPU-Paket-Download |
| **Arbeitsprozess** | `pythonw.exe -X utf8 -m transkriptor --worker <auftrag.json>` | Audio lesen, Whisper, Sprechererkennung, TXT/PDF schreiben |
| **GPU-Prüfung** | `pythonw.exe -X utf8 -m transkriptor --gpu-probe` | prüft, ob Whisper mit CUDA wirklich rechnet |

Warum getrennte Prozesse: Native Bibliotheken (CUDA, cuDNN, ONNX Runtime) können bei fehlenden
DLLs oder Treiberproblemen den Prozess hart beenden, ohne dass Python eine Ausnahme sieht. Im
Arbeitsprozess trifft das nie das Hauptfenster. Zudem beendet „Abbrechen“ den Prozess sofort –
auch mitten in einem Modell-Download oder einer langen Rechnung.

```mermaid
sequenceDiagram
    participant UI as Oberfläche
    participant W as Arbeitsprozess
    UI->>W: Start mit Auftragsdatei (JSON)
    W-->>UI: @@{"t":"status","key":"st_model_download","args":{...}}
    W-->>UI: @@{"t":"progress","overall":0.42}
    W-->>UI: @@{"t":"log","key":"log_saved","args":{"path":"..."}}
    W-->>UI: @@{"t":"file_done","index":0,"outputs":[...]}
    W-->>UI: @@{"t":"done","ok":3,"total":3}
    UI->>W: Pause = Prozess anhalten (NtSuspendProcess bzw. SIGSTOP)
    UI->>W: Abbrechen = Prozess beenden
```

### Module (`src/transkriptor`)

| Datei | Inhalt |
|---|---|
| `__main__.py` | Einstieg: Oberfläche, `--worker`, `--gpu-probe` |
| `app.py` | Hauptfenster, Infobereich, Sprachauswahl beim ersten Start, Einstellungen (eingeklappte Sprachliste, GPU, Speicherort), nur eine Instanz |
| `runner.py` | Warteschlange, Zustand je Datei, Start/Pause/Abbruch des Arbeitsprozesses |
| `remote/`, `remote_dialog.py` | Fernzugriff: HTTPS-Server, Kopplung, Eingangsordner, Fenster mit QR-Code |
| `worker.py` | Ablauf eines Auftrags, Fortschrittsgewichtung, Meldungen |
| `engine.py` | Decoder, Modellverwaltung, Whisper, Sprechererkennung, Wort-Sprecher-Zuordnung |
| `export.py` | TXT- und PDF-Ausgabe, eindeutige Dateinamen |
| `gpu.py` | GPU-Paket (Download, SHA-256, Entpacken), DLL-Suchpfad, GPU-Prüfung |
| `i18n.py` | 11 Oberflächensprachen, 173 Texte je Sprache, Sprachnamen, Schriften, Zahlenformat |
| `settings.py` / `paths.py` | Einstellungen (JSON, atomar geschrieben), Speicherorte |
| `linux.py` | nur Linux: Programmstart, Ersatzbibliotheken, Schriften, Startmenü, Aufräumen beim Beenden (Abschnitt 8) |

## 2. Ablauf je Datei

### 2.1 Audio lesen
- PyAV (mit FFmpeg, siehe Abschnitt 7) öffnet den Container, nimmt die erste Tonspur und rechnet mit
  `AudioResampler(format="s16", layout="mono", rate=16000)` um → float32 im Bereich −1 … 1.
- Defekte Pakete (`InvalidDataError`) werden übersprungen; Fortschritt aus den Paket-Zeitstempeln.
- Keine Tonspur / leere Spur → Meldung „keine lesbare Tonspur gefunden“, der Stapel läuft weiter.
- Eigener Decoder statt `faster_whisper.decode_audio`, weil dessen Aufruf mit PyAV ≥ 19 scheitert
  (entfernter Parameter `metadata_errors`).

### 2.2 Spracherkennung (Whisper)

| | CPU | GPU (CUDA) |
|---|---|---|
| Rechenformat | `int8` | `float16` |
| Threads | logische Kerne ÷ 2 (z. B. 12 bei 24 Threads) | – |
| Verfahren | sequenziell, `beam_size=5`, `condition_on_previous_text=False` | `BatchedInferencePipeline`, `batch_size=16`, `beam_size=5` |
| Sprachabschnitte | Silero VAD, `min_silence_duration_ms=500` | Silero VAD |
| Wort-Zeitstempel | nur bei Sprechererkennung | nur bei Sprechererkennung |

- Sprache: fest (de/fr/en/lb) oder `None` = automatische Erkennung je Datei.
  Beim ZLS-Modell wird ohne Angabe automatisch `lb` verwendet.
- Modelle (CTranslate2-Format) werden per `huggingface_hub.snapshot_download` in
  `%LOCALAPPDATA%\<Datenordner>\models\<repo>` geladen; der Byte-Fortschritt wird über
  eine eigene `tqdm`-Klasse abgegriffen. Ist ein Modell vollständig vorhanden (`config.json`,
  `model.bin`, `tokenizer.json`, `vocabulary.*`), erfolgt kein Netzwerkzugriff.

| Kürzel | Repository | Größe |
|---|---|---|
| tiny / base / small / medium / large-v3 | `Systran/faster-whisper-*` | 75 MB … 3,1 GB |
| large-v3-turbo | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` | 1,6 GB |
| lb-zls | `ZLSCompLing/Whisper-Large-V3-Turbo-Luxembourgish-fp16` | 1,6 GB |

### 2.3 Sprechererkennung
- `sherpa_onnx.OfflineSpeakerDiarization` mit
  - Segmentierung: pyannote *segmentation-3.0* (ONNX, MIT),
  - Stimm-Merkmale: WeSpeaker *ResNet34-LM* (VoxCeleb, CC BY 4.0),
  - Clustering: `FastClustering`, Schwelle 0,5 oder feste Anzahl (2–10),
  - `min_duration_on=0.3 s`, `min_duration_off=0.5 s`, bis zu 8 Threads.
- Beide Modelle (32 MB) sind im Installer enthalten; beim Start aus dem Quellcode werden sie bei
  Bedarf mit fester Revision geladen und per SHA-256 geprüft.
- Kein Hugging-Face-Konto, kein Token, keine PyTorch-Installation nötig.

### 2.4 Zuordnung Wort ↔ Sprecher
1. Jedes Wort erhält den Sprecher mit der größten zeitlichen Überlappung; ohne Überlappung den
   nächstgelegenen Abschnitt (max. 2 s), sonst den vorherigen Sprecher.
2. Glättung: Einschübe mit < 3 Wörtern und < 1 s zwischen zwei Abschnitten desselben Sprechers werden diesem zugeschlagen.
3. Neue Zeile bei Sprecherwechsel oder neuem Whisper-Abschnitt.
4. Zeilen desselben Sprechers, die mitten im Satz getrennt wurden (kein Satzzeichen am Ende, Lücke ≤ 1 s), werden zusammengeführt.
5. Nummerierung nach erstem Auftreten: „Sprecher 1“, „Sprecher 2“ …

### 2.5 Ausgabe
- TXT (UTF-8, unter Windows CRLF): Kopf (Titel, Erstellt, Sprache, Modell · Rechenwerk, Dauer,
  ggf. Sprecheranzahl), Leerzeile, Text.
  - mit Zeitstempeln: eine Zeile je Abschnitt `[HH:MM:SS] Sprecher n: …`, Leerzeile bei Sprecherwechsel
  - ohne Zeitstempel: Absatz je Sprecherbeitrag bzw. je Pause ≥ 2 s
- PDF: HTML → `QTextDocument` → `QPdfWriter` (A4, Ränder 18 mm, 300 dpi), Schriften eingebettet,
  Ligaturen aus (`liga`, `clig`), Titel/Ersteller als Metadaten, kein Autor.
- Schreiben über `<name>.part` und atomares Umbenennen; vorhandene Dateien werden nie überschrieben.
- Beschriftungen folgen der Oberflächensprache zum Startzeitpunkt des Auftrags.

### 2.6 Fortschritt
Gleichgewichtet je Datei: Lesen 5 %, Transkription 90 % (mit Sprechererkennung 75 %),
Sprechererkennung 15 %, Rest Speichern. Meldungen höchstens alle 0,2 s.

## 3. Auftrag und Meldungen

Auftragsdatei (`%LOCALAPPDATA%\<Datenordner>\jobs\job-<zeit>.json`, wird danach gelöscht):

```json
{
  "files": ["C:\\…\\Aufnahme.mp4"], "language": "de", "model": "large-v3",
  "device": "cuda", "gpu_name": "NVIDIA GeForce RTX 3090", "ui_lang": "de",
  "timestamps": true, "diarize": true, "num_speakers": 0,
  "formats": ["txt", "pdf"], "out_dir": ""
}
```

Meldungen auf stdout, je Zeile `@@` + JSON (ASCII-sicher). Texte werden nur als
Übersetzungsschlüssel mit Argumenten übertragen und erst in der Oberfläche übersetzt (verschachtelte
Schlüssel möglich, z. B. `{"key": "lang_de"}`). Dadurch folgt auch ein laufender Auftrag einer
Sprachumschaltung.

| `t` | Bedeutung |
|---|---|
| `status` | Statuszeile (`key`, `args`) |
| `progress` | Gesamtfortschritt 0 … 1 |
| `log` | Protokollzeile (`key`, `args`) |
| `file_done` | Datei fertig, Liste der Ausgabedateien |
| `file_error` | Datei fehlgeschlagen (Details im `log`) |
| `done` | Auftrag beendet (`ok`, `total`) |
| `fatal` | Auftrag konnte nicht starten (z. B. Modell-Download gescheitert) |

Beendet sich der Prozess ohne `done`/`fatal`, meldet die Oberfläche einen Absturz mit den letzten
Zeilen von stderr; lief er auf der GPU, wird die gespeicherte GPU-Prüfung verworfen.

## 4. GPU

Windows:

- CTranslate2 4.9.2 (Windows) ist mit CUDA 12.8 gebaut und lädt zur Laufzeit `cublas64_12.dll`
  sowie die cuDNN-9-Teilbibliotheken.
- GPU-Paket (nur auf Wunsch, ~1,3 GB Download, ~1,8 GB entpackt):

| Paket | Datei | SHA-256 |
|---|---|---|
| cuBLAS 12.9.2.10 | `nvidia_cublas_cu12-12.9.2.10-py3-none-win_amd64.whl` | `623f4302…19f560661` |
| cuDNN 9.29.0.40 | `nvidia_cudnn_cu12-9.29.0.40-py3-none-win_amd64.whl` | `69e3b98a…14ba97088` |

  Entpackt werden nur `nvidia/cublas/bin/*.dll` (ohne nvblas) und `nvidia/cudnn/bin/*.dll` nach
  `%LOCALAPPDATA%\<Datenordner>\gpu`. Der Austausch erfolgt atomar über einen Zwischenordner.
- Vor dem Import von CTranslate2 wird der Ordner vorne in `PATH` eingetragen und per
  `os.add_dll_directory` registriert.

Linux:

- Die Linux-Wheels von CTranslate2 4.9.2 sind mit `WITH_CUDNN=OFF` und `CUDA_DYNAMIC_LOADING=ON` gebaut: Zur Laufzeit wird nur
  `libcublas.so.12` geladen, cuDNN entfällt.
- GPU-Paket (~0,6 GB Download, ~0,8 GB entpackt): `nvidia_cublas_cu12-12.9.2.10-py3-none-manylinux_2_27_x86_64.whl`,
  SHA-256 `e4f53a8c…b2104c1702`; entpackt werden `libcublas.so.12` und `libcublasLt.so.12`.
- Vor dem Import von CTranslate2 lädt `gpu.setup_dll_path` beide Bibliotheken mit vollem Pfad. CTranslate2 findet sie danach über
  ihren Namen; `LD_LIBRARY_PATH` bleibt unverändert.

Beide:

- GPU-Prüfung: lädt das Modell `tiny` mit `float16` auf CUDA und transkribiert 3 s Rauschen
  (Windows: Encoder → cuDNN, Decoder → cuBLAS; Linux: beides cuBLAS). Ergebnis und Schlüssel (CTranslate2-Version + Paketversion)
  werden gespeichert; „Rechenwerk: Automatisch“ nutzt die GPU nur bei gültiger, erfolgreicher Prüfung.
- Scheitert das Laden auf CUDA mit einer Ausnahme, fällt der Arbeitsprozess auf die CPU zurück.

## 5. Oberflächensprachen

- `i18n.py` enthält 173 Texte je Sprache für Deutsch, Englisch, Chinesisch (vereinfacht),
  Hindi, Spanisch, Französisch, Arabisch (Hocharabisch), Bengali, Portugiesisch (europäisch),
  Russisch und Urdu. Fehlende Texte fallen auf Englisch, dann Deutsch zurück.
- Erster Start: Fenster zur Sprachauswahl (`EDITION["ask_language"]`, vorgewählt Englisch); seine Texte wechseln sofort mit der
  Markierung. Spätere Umschaltung in den Einstellungen; die Sprachliste ist dort ein
  einklappbarer Bereich (`QToolButton` mit Pfeil), **standardmäßig eingeklappt**.
- Die Liste zeigt jede Sprache in ihrer eigenen Schrift plus Namen in der aktuellen Sprache
  (z. B. „العربية الفصحى — Arabisch (Hocharabisch)“).
- Umschaltung ohne Neustart: alle Texte und Auswahllisten werden neu gesetzt (die Auswahl bleibt
  erhalten); bei Arabisch/Urdu `Qt.RightToLeft` für die ganze Anwendung.
- Für Chinesisch, Hindi und Bengali wird die passende Windows-Schrift gesetzt (`i18n.font_families`), sonst mischt Windows die Zeichen
  aus mehreren Schriften. Unter Linux bleibt die Systemschrift vorn, dahinter steht die passende Noto-Schrift.
- Texte, die unter Linux anders lauten (Firewall, Autostart, GPU-Paket), stehen in `i18n.LINUX_STRINGS`.
- Meldungsfenster nutzen eigene, übersetzte Schaltflächen.
- Platzhalter werden geprüft: Der Oberflächentest sucht nach jeder Umschaltung nach offenen `{…}`.

## 6. Einstellungen und Speicherorte

| Was | Windows | Linux |
|---|---|---|
| Programm | `%LOCALAPPDATA%\Programs\<Programmordner>` | AppImage-Datei bzw. `/opt/transkriptor` |
| Einstellungen | `%APPDATA%\<Datenordner>\settings.json` | `~/.config/transkriptor/settings.json` |
| Modelle, GPU-Paket, Aufträge | `%LOCALAPPDATA%\<Datenordner>\` | `~/.local/share/transkriptor/` |

Unter Linux gelten `XDG_CONFIG_HOME` und `XDG_DATA_HOME`, falls gesetzt.

`settings.json` enthält: `ui_language`, `rec_language`, `model`, `device`, `out_format`,
`timestamps`, `diarize`, `num_speakers`, `out_dir`, `gpu_probe`, `window_geometry`, `tray_on_close` und die Vorgaben des
Fernzugriffs (`remote_*`).
Für Tests lassen sich die Orte über `TRANSKRIPTOR_CONFIG_DIR` und `TRANSKRIPTOR_DATA_DIR` umlenken.

## 7. Windows-Build (`installer/build_windows.sh`)

Der Installer wird vollständig unter Linux erzeugt:

1. **Python 3.12.10 embeddable** von python.org (SHA-256 geprüft). `python312._pth`:
   `python312.zip`, `.`, `Lib\site-packages`, `..\app`, `import site`.
2. **Pakete** mit `pip install --target … --platform win_amd64 --python-version 3.12 --only-binary=:all:`
   aus der fest gepinnten `requirements.txt`.
3. **FFmpeg tauschen:** Die PyAV-Wheels enthalten ein FFmpeg mit x264 und x265 (GPL). `installer/build_ffmpeg.sh` baut dieselbe
   FFmpeg-Version (9.0.2) mit MinGW ohne GPL-Teile, ohne Netzwerk und ohne Video-Encoder; `installer/swap_ffmpeg.py` ersetzt die DLLs in
   `av.libs`, schreibt die DLL-Namen in den PyAV-Modulen um und prüft, dass jede benötigte Funktion vorhanden ist. FFmpeg meldet danach die
   Lizenz „LGPL version 2.1 or later“. Das Paket wird dadurch etwa 45 MB kleiner.
4. **PySide6 verschlanken** (`installer/trim_pyside.py`): nur QtCore/QtGui/QtWidgets/QtNetwork und die Plugins
   `qwindows`, `qoffscreen`, `qmodernwindowsstyle`, `qico` (218 MB → ca. 40 MB).
5. **MSVC-Laufzeit** (`msvcp140*.dll`, `concrt140.dll`, `vcruntime140_1.dll`) aus dem PySide6-Paket in den Python-Ordner.
6. **Modelle der Sprechererkennung** mit fester Revision und SHA-256.
7. **Starter** `Transkriptor.exe` (MinGW, C, ~80 KB, Symbol und Versionsinfo): setzt
   `TRANSKRIPTOR_HOME/PYTHON/PYTHONW`, registriert den Python-Ordner als DLL-Verzeichnis, lädt
   `python312.dll` und ruft `Py_Main(-X utf8 -m transkriptor …)` auf. Dadurch erscheint das Programm
   in Taskleiste und Task-Manager als „Transkriptor“. Python findet `python312._pth` neben der DLL.
8. **NSIS-Installer** (Sprache nach Windows: Englisch, Deutsch, Französisch, Spanisch, Portugiesisch, Russisch, Chinesisch, Arabisch, Hindi; LZMA solid): Benutzerinstallation ohne Adminrechte, Verknüpfungen,
   Eintrag unter „Apps“. Die Deinstallation entfernt nur eigene Dateien (nie den Zielordner rekursiv)
   und fragt, ob Modelle/GPU-Paket/Einstellungen ebenfalls gelöscht werden sollen.

Ergebnis: `dist/<installer_name>.exe` (ca. 102 MB, installiert ca. 360 MB) plus `.sha256`.

## 8. Linux

### Unterschiede im Programm

| Aufgabe | Windows (`remote/winconf.py`) | Linux (`remote/linuxconf.py`, `linux.py`) |
|---|---|---|
| Firewall | Regel für das Programm (netsh) | Portfreigabe in ufw oder firewalld über pkexec; gemerkt in `remote/firewall.json`, weil sich der Zustand ohne Administratorrechte nicht lesen lässt |
| Autostart | Registrierung (`Run`) | `~/.config/autostart/*.desktop` |
| Wachhalten | `SetThreadExecutionState` | `systemd-inhibit --what=sleep`; endet das Programm, schließt sich die Leitung zum Hilfsprozess und die Sperre ist aufgehoben |
| Abmelden | `commitDataRequest` | SIGTERM, SIGINT, SIGHUP: sichern und beenden |
| Ende des Arbeitsprozesses | mit dem Programm | zusätzlich `PR_SET_PDEATHSIG`: endet auch bei einem Absturz des Programms |
| PDF | Qt-Plattform `windows` | Qt-Plattform `offscreen`, keine Verbindung zum Bildschirm nötig |

`remote/system.py` wählt das passende Modul. Beim Start mit `--tray` wartet das Programm unter Linux bis zu 20 Sekunden auf den
Infobereich; kommt er nicht, erscheint das Fenster minimiert.

### Build (`installer/build_linux.sh`)

Läuft vollständig in einem Container mit glibc 2.34 (`installer/linux/Dockerfile`, Grundlage `manylinux_2_34`):

1. **Python 3.12.16** aus python-build-standalone (SHA-256 geprüft).
2. **Pakete** aus der fest gepinnten `requirements.txt`, nur Wheels.
3. **FFmpeg tauschen:** `installer/build_ffmpeg.sh … linux` baut FFmpeg 9.0.2 mit denselben Schaltern wie für Windows;
   `installer/linux/swap_ffmpeg.py` schreibt die Verweise der PyAV-Module mit `patchelf` um und prüft, dass jede benötigte Funktion samt
   Versionsangabe vorhanden ist.
4. **Modelle der Sprechererkennung** mit fester Revision und SHA-256.
5. **Verschlanken** (`installer/linux/trim.py`): Aus Qt bleiben die Plugins für X11, Wayland, GTK und das Desktop-Portal; aus Python verschwinden
   Tk, Terminalfunktionen, Tests und `_dbm` (Berkeley DB).
6. **Schriften** (Noto Sans für Latein/Kyrillisch/Griechisch, Arabisch, Bengali, Devanagari, vereinfachtes Chinesisch) und **Ersatzbibliotheken**
   im Ordner `lib`: `linux.preload_libraries` lädt sie nur, wenn das System die jeweilige Bibliothek nicht hat (oft `libxcb-cursor`).
7. **Prüfung** mit `tools/check_linux_bundle.py`: Abhängigkeiten, glibc- und libstdc++-Versionen, keine GPL-Teile im FFmpeg.
8. **AppImage:** statischer Starter `type2-runtime` 20251108 (braucht kein libfuse2) und ein SquashFS-Archiv mit zstd.
9. **.deb:** dieselben Dateien unter `/opt/transkriptor`, dazu `/usr/bin/transkriptor`, Startmenü-Eintrag und Symbol; ohne Installationsskripte.

Der Starter setzt weder `LD_LIBRARY_PATH` noch `PYTHONPATH`, damit Programme, die Transkriptor öffnet (Dateimanager, Browser), ungestört bleiben.

## 9. Tests

| Test | Werkzeug | Ergebnis (3.0.0) |
|---|---|---|
| Oberfläche | `tools/gui_smoke_test.py`, Linux ohne Bildschirm | 74/74: Sprachauswahl beim ersten Start, eingeklappte Liste, 11 Sprachen umgeschaltet und gespeichert, Schreibrichtung, keine offenen Platzhalter, LB→ZLS, echter Lauf |
| Fernzugriff | `tools/remote_test.py`, Linux und Windows 11 | 56/56: Kopplung, Rechte, Übertragung mit Unterbrechung, Warteschlange, Pause, Transkripte, Sperren |
| Installiertes Programm | `tools/remote_exe_test.py`, Windows 11 | `tiny` auf der CPU und `large-v3` auf einer RTX 3090: Transkript plausibel, zwei Sprecher, PDF gültig |
| Tonformate | Decoder des installierten Programms, Windows 11 | 24 Dateien: alle Formate der README, dazu AMR schmal- und breitbandig, AC-3, E-AC-3, DTS, ALAC, AV1- und HEVC-Videos |
| Setup | Windows 11 | Installation, Update von Version 2 mit Übernahme der Daten, Setup bei laufendem Programm, Deinstallation |
| Linux-Pakete | `tools/linux_test.py` von außen: .deb unter Debian 12 und Ubuntu 22.04, AppImage unter Ubuntu 24.04, Fedora 45, openSUSE Tumbleweed und Arch (Container, X11) | je 15/15: zehn Aufnahmen in allen Formaten, zwei Sprecher, PDF, zweiter Start, SIGTERM, Absturz, Startmenü |
| Linux-Systemfunktionen | Container mit systemd | Freigabe und Portwechsel mit echtem ufw und firewalld, Autostart, Sperre des Bereitschaftsmodus auch nach hartem Ende aufgehoben |
| Linux: Wayland und GTK | Debian 12 mit Weston bzw. GTK 3 | Fenster startet, keine Fehler |
| Linux: GPU-Paket | echter Download | Prüfsumme, Entpacken und Laden von cuBLAS 12.9 in Ordnung; gerechnet wurde damit mangels NVIDIA-Karte nicht |
| Windows-Paket | `tools/check_windows_bundle.py` | 162 PE-Dateien x64, alle DLL-Abhängigkeiten auflösbar, Pflichtdateien vorhanden |
| Sprechererkennung | deutscher Dialog (6 Beiträge), französischer Dialog (4 Beiträge) | 2 Sprecher, alle Beiträge richtig zugeordnet |
| Sprachen | automatische Erkennung | DE 100 %, FR 100 %, EN 99 %; LB ohne ZLS-Modell als DE erkannt |
| Geschwindigkeit | Aufnahme von 10:10 min, zwei Sprecher, Windows 11 | `large-v3` auf RTX 3090: 1:36 min (Transkription 44 s); `small` auf einem 12-Kern-Prozessor: 2:51 min (Transkription 2:00 min) |

Die Testaufnahmen erzeugt `tools/make_test_media.py` mit synthetischen Stimmen (Piper).

Nicht geprüft: Transkription auf einer NVIDIA-Karte unter Linux, Linux auf einem echten Arbeitsplatz mit GNOME oder KDE, Windows 10, der Download des GPU-Pakets aus dem Programm heraus (geprüft wurde mit vorhandenen CUDA-Bibliotheken), Verbindung
über WLAN und Tailscale mit einem echten Handy (geprüft wurde im Android-Emulator).
