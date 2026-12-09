# Technische Beschreibung – Transkriptor (W01 V2)

Version 2.0.0 · Herausgeber: dddddeerfs · App-ID `dddddeerfs.Transkriptor.W01` · Namensschema: „W01“ = Programm Nr. 1 der Reihe, „V2“ = Version 2.

## 1. Architektur

Das Programm besteht aus drei Prozessarten:

| Prozess | Start | Aufgabe |
|---|---|---|
| **Oberfläche** | `Transkriptor.exe` (C-Starter, lädt das eingebettete Python und führt `-m transkriptor` aus) | Fenster, Einstellungen, Auftragssteuerung, GPU-Paket-Download |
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
    UI->>W: Abbrechen = Prozess beenden
```

### Module (`src/transkriptor`)

| Datei | Inhalt |
|---|---|
| `__main__.py` | Einstieg: Oberfläche, `--worker`, `--gpu-probe` |
| `app.py` | Hauptfenster, Einstellungsdialog (eingeklappte Sprachliste, GPU, Speicherort), Steuerung der Prozesse |
| `worker.py` | Ablauf eines Auftrags, Fortschrittsgewichtung, Meldungen |
| `engine.py` | Decoder, Modellverwaltung, Whisper, Sprechererkennung, Wort-Sprecher-Zuordnung |
| `export.py` | TXT- und PDF-Ausgabe, eindeutige Dateinamen |
| `gpu.py` | GPU-Paket (Download, SHA-256, Entpacken), DLL-Suchpfad, GPU-Prüfung |
| `i18n.py` | 11 Oberflächensprachen, 122 Texte je Sprache, Sprachnamen, Zahlenformat |
| `settings.py` / `paths.py` | Einstellungen (JSON, atomar geschrieben), Speicherorte |

## 2. Ablauf je Datei

### 2.1 Audio lesen
- PyAV (mit eingebautem FFmpeg) öffnet den Container, nimmt die erste Tonspur und rechnet mit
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
  `%LOCALAPPDATA%\Transkriptor (W01 V2)\models\<repo>` geladen; der Byte-Fortschritt wird über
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

Auftragsdatei (`%LOCALAPPDATA%\Transkriptor (W01 V2)\jobs\job-<zeit>.json`, wird danach gelöscht):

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

- CTranslate2 4.9.2 (Windows) ist mit CUDA 12.8 gebaut und lädt zur Laufzeit `cublas64_12.dll`
  sowie die cuDNN-9-Teilbibliotheken.
- GPU-Paket (nur auf Wunsch, ~1,3 GB Download, ~1,8 GB entpackt):

| Paket | Datei | SHA-256 |
|---|---|---|
| cuBLAS 12.9.2.10 | `nvidia_cublas_cu12-12.9.2.10-py3-none-win_amd64.whl` | `623f4302…19f560661` |
| cuDNN 9.29.0.40 | `nvidia_cudnn_cu12-9.29.0.40-py3-none-win_amd64.whl` | `69e3b98a…14ba97088` |

  Entpackt werden nur `nvidia/cublas/bin/*.dll` (ohne nvblas) und `nvidia/cudnn/bin/*.dll` nach
  `%LOCALAPPDATA%\Transkriptor (W01 V2)\gpu`. Der Austausch erfolgt atomar über einen Zwischenordner.
- Vor dem Import von CTranslate2 wird der Ordner vorne in `PATH` eingetragen und per
  `os.add_dll_directory` registriert.
- GPU-Prüfung: lädt das Modell `tiny` mit `float16` auf CUDA und transkribiert 3 s Rauschen
  (Encoder → cuDNN, Decoder → cuBLAS). Ergebnis und Schlüssel (CTranslate2-Version + Paketversion)
  werden gespeichert; „Rechenwerk: Automatisch“ nutzt die GPU nur bei gültiger, erfolgreicher Prüfung.
- Scheitert das Laden auf CUDA mit einer Ausnahme, fällt der Arbeitsprozess auf die CPU zurück.

## 5. Oberflächensprachen

- `i18n.py` enthält 122 Texte je Sprache für Deutsch, Englisch, Chinesisch (vereinfacht),
  Hindi, Spanisch, Französisch, Arabisch (Hocharabisch), Bengali, Portugiesisch (europäisch),
  Russisch und Urdu. Fehlende Texte fallen auf Englisch, dann Deutsch zurück.
- Erster Start: `ui_language = "de"`. Umschaltung in den Einstellungen; die Sprachliste ist ein
  einklappbarer Bereich (`QToolButton` mit Pfeil), **standardmäßig eingeklappt**.
- Die Liste zeigt jede Sprache in ihrer eigenen Schrift plus Namen in der aktuellen Sprache
  (z. B. „العربية الفصحى — Arabisch (Hocharabisch)“).
- Umschaltung ohne Neustart: alle Texte und Auswahllisten werden neu gesetzt (die Auswahl bleibt
  erhalten); bei Arabisch/Urdu `Qt.RightToLeft` für die ganze Anwendung.
- Meldungsfenster nutzen eigene, übersetzte Schaltflächen.
- Platzhalter werden geprüft: Der Oberflächentest sucht nach jeder Umschaltung nach offenen `{…}`.

## 6. Einstellungen und Speicherorte

| Was | Wo |
|---|---|
| Programm | `%LOCALAPPDATA%\Programs\Transkriptor (W01 V2)` |
| Einstellungen | `%APPDATA%\Transkriptor (W01 V2)\settings.json` |
| Modelle, GPU-Paket, Aufträge | `%LOCALAPPDATA%\Transkriptor (W01 V2)\` |

`settings.json` enthält: `ui_language`, `rec_language`, `model`, `device`, `out_format`,
`timestamps`, `diarize`, `num_speakers`, `out_dir`, `gpu_probe`, `window_geometry`.
Für Tests lassen sich die Orte über `TRANSKRIPTOR_CONFIG_DIR` und `TRANSKRIPTOR_DATA_DIR` umlenken.

## 7. Windows-Build (`installer/build_windows.sh`)

Der Installer wird vollständig unter Linux erzeugt:

1. **Python 3.12.10 embeddable** von python.org (SHA-256 geprüft). `python312._pth`:
   `python312.zip`, `.`, `Lib\site-packages`, `..\app`, `import site`.
2. **Pakete** mit `pip install --target … --platform win_amd64 --python-version 3.12 --only-binary=:all:`
   aus der fest gepinnten `requirements.txt`.
3. **PySide6 verschlanken** (`installer/trim_pyside.py`): nur QtCore/QtGui/QtWidgets und die Plugins
   `qwindows`, `qoffscreen`, `qmodernwindowsstyle`, `qico` (218 MB → ca. 40 MB).
4. **MSVC-Laufzeit** (`msvcp140*.dll`, `concrt140.dll`, `vcruntime140_1.dll`) aus dem PySide6-Paket in den Python-Ordner.
5. **Modelle der Sprechererkennung** mit fester Revision und SHA-256.
6. **Starter** `Transkriptor.exe` (MinGW, C, ~80 KB, Symbol und Versionsinfo): setzt
   `TRANSKRIPTOR_HOME/PYTHON/PYTHONW`, registriert den Python-Ordner als DLL-Verzeichnis, lädt
   `python312.dll` und ruft `Py_Main(-X utf8 -m transkriptor …)` auf. Dadurch erscheint das Programm
   in Taskleiste und Task-Manager als „Transkriptor“. Python findet `python312._pth` neben der DLL.
7. **NSIS-Installer** (Deutsch, LZMA solid): Benutzerinstallation ohne Adminrechte, Verknüpfungen,
   Eintrag unter „Apps“. Die Deinstallation entfernt nur eigene Dateien (nie den Zielordner rekursiv)
   und fragt, ob Modelle/GPU-Paket/Einstellungen ebenfalls gelöscht werden sollen.

Ergebnis: `dist/Transkriptor-W01-V2-Setup-2.0.0-x64.exe` (ca. 110 MB, installiert ca. 390 MB) plus `.sha256`.

## 8. Tests

| Test | Werkzeug | Ergebnis (Stand 2.0.0) |
|---|---|---|
| Testdateien | `tools/make_test_media.py` (Piper-Stimmen, zwei Sprecher im Dialog) | mp3, aac, mp4, mkv, webm, m4a, Video ohne Ton |
| Formate | Arbeitsprozess, Modell `small`, Sprechererkennung | 5/5 Formate korrekt; Video ohne Ton gemeldet, Stapel lief weiter |
| Sprechererkennung | deutscher Dialog (6 Beiträge), französischer Dialog (4 Beiträge) | 2 Sprecher, alle Beiträge richtig zugeordnet |
| Sprachen | automatische Erkennung | DE 100 %, FR 100 %, EN 99 %; LB ohne ZLS-Modell als DE erkannt |
| Luxemburgisch | ZLS-Modell, `language=lb` | Satz nahezu wortgenau (siehe README) |
| Oberflächen-Schriften | TXT/PDF mit Oberfläche AR, ZH, HI | korrekt gesetzt, RTL im PDF |
| Oberfläche | `tools/gui_smoke_test.py` | alle Prüfungen bestanden (Standard DE, eingeklappte Liste, 11 Sprachen umgeschaltet und gespeichert, RTL, keine offenen Platzhalter, LB→ZLS, echter Lauf) |
| Windows-Paket | `tools/check_windows_bundle.py` | 177 PE-Dateien x64, alle DLL-Abhängigkeiten auflösbar, Pflichtdateien vorhanden |
| Geschwindigkeit | `small`, CPU mit 2 Threads, mit Sprechererkennung | ca. 1,4–1,9 × Echtzeit (auf einem 12-Kern-Prozessor und mit GPU deutlich schneller) |

Nicht automatisiert geprüft: die Ausführung unter einem echten Windows 11 und mit einer echten
NVIDIA-GPU (die Build-Umgebung hat weder Windows noch GPU).
