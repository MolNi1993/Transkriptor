<p align="center">
  <img src="src/transkriptor/assets/icon-512.png" width="112" alt="Transkriptor-Symbol">
</p>

<h1 align="center">Transkriptor (W01 V2)</h1>

<p align="center">
  Audio- und Videodateien lokal in Text umwandeln – mit Zeitstempeln, Sprechererkennung<br>
  und Ausgabe als TXT oder PDF. Für Windows 11 (64 Bit), ohne Cloud.
</p>

<p align="center">
  <img alt="Windows 11" src="https://img.shields.io/badge/Windows%2011-64%20Bit-0078D4">
  <img alt="Version" src="https://img.shields.io/badge/Version-2.0.0-5b4bdb">
  <img alt="Lizenz" src="https://img.shields.io/badge/Lizenz-MIT-2ea44f">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB">
</p>

<p align="center"><b>Deutsch</b> · <a href="README.en.md">English</a></p>

![Hauptfenster nach einer Transkription](docs/images/hauptfenster.png)

## Inhalt

- [Funktionen](#funktionen)
- [Installation](#installation)
- [Bedienung](#bedienung)
- [Sprache der Benutzeroberfläche](#sprache-der-benutzeroberfläche)
- [Aufnahmesprachen und Modelle](#aufnahmesprachen-und-modelle)
- [Ausgabe](#ausgabe)
- [GPU-Beschleunigung (NVIDIA)](#gpu-beschleunigung-nvidia)
- [Datenschutz](#datenschutz)
- [Technik](#technik)
- [Aus dem Quellcode starten und selbst bauen](#aus-dem-quellcode-starten-und-selbst-bauen)
- [Bekannte Grenzen](#bekannte-grenzen)
- [Lizenz](#lizenz)

## Funktionen

- **Formate:** mp3, aac, m4a, wav, flac, ogg, opus, wma sowie mp4, mkv, webm, mov, avi, m4v, ts – ohne separate FFmpeg-Installation
- **Aufnahmesprachen:** Deutsch, Französisch, Englisch, Luxemburgisch und automatische Erkennung
- **Luxemburgisch mit Spezialmodell:** das vom *Zenter fir d'Lëtzebuerger Sprooch* (ZLS) nachtrainierte Whisper-Modell wird bei „Luxemburgisch“ automatisch gewählt
- **Zeitstempel** `[HH:MM:SS]` pro Abschnitt (abschaltbar)
- **Sprechererkennung** („Sprecher 1“, „Sprecher 2“ …) – läuft offline auf der CPU, ohne Konto oder Zugangsschlüssel; Anzahl automatisch oder fest (2–10)
- **Ausgabe als TXT, PDF oder beides**; vorhandene Dateien werden nie überschrieben
- **Fortschrittsanzeige**, Status je Datei, Protokoll, Stapelverarbeitung beliebig vieler Dateien, Ziehen-und-Ablegen (auch ganze Ordner)
- **11 Sprachen der Benutzeroberfläche**, Standard Deutsch, umschaltbar in den Einstellungen; Arabisch und Urdu von rechts nach links
- **CPU oder NVIDIA-GPU** (z. B. RTX 3090): GPU-Paket per Knopfdruck, automatische Prüfung, Rückfall auf CPU
- **Robust:** die Transkription läuft in einem eigenen Prozess; „Abbrechen“ wirkt sofort, eine fehlerhafte Datei bricht den Stapel nicht ab
- **Offline nach dem ersten Modell-Download**, keine Telemetrie, keine Protokolldateien

## Installation

1. Unter [**Releases**](../../releases) die Datei `Transkriptor-W01-V2-Setup-2.0.0-x64.exe` herunterladen.
2. Doppelklick. Installiert wird **für den aktuellen Benutzer, ohne Administratorrechte** nach
   `%LOCALAPPDATA%\Programs\Transkriptor (W01 V2)` – mit Startmenü- und Desktop-Verknüpfung.
3. Der Installer ist nicht code-signiert. Windows SmartScreen zeigt deshalb beim ersten Start
   „Der Computer wurde durch Windows geschützt“ → **Weitere Informationen → Trotzdem ausführen**.
   Die SHA-256-Prüfsumme steht neben der Datei im Release.

Python, FFmpeg oder andere Programme werden **nicht** benötigt – alles ist im Installer enthalten
(ca. 110 MB). Die Whisper-Modelle lädt das Programm beim ersten Gebrauch selbst herunter.

Deinstallation über *Einstellungen → Apps* oder `Deinstallieren.exe`. Dabei wird gefragt, ob auch
Modelle, GPU-Paket und Einstellungen gelöscht werden sollen.

## Bedienung

1. Dateien in das Fenster ziehen oder **Hinzufügen …** klicken (Strg+O).
2. **Sprache der Aufnahme**, **Modell**, **Rechenwerk** und **Ausgabe** wählen;
   optional **Zeitstempel** und **Sprecher erkennen** einschalten.
3. Optional einen **Zielordner** wählen (leer = neben der Originaldatei).
4. **Transkription starten.** Fortschritt und Protokoll zeigen den Stand, ein Häkchen markiert fertige Dateien.
5. **Zielordner öffnen** zeigt die Ergebnisse.

Die zuletzt gewählten Optionen bleiben gespeichert.

## Sprache der Benutzeroberfläche

Unter **Einstellungen → Sprache der Benutzeroberfläche**. Nach der Installation ist die Oberfläche
**Deutsch**. Die Liste der wählbaren Sprachen ist **standardmäßig eingeklappt** und öffnet sich mit
einem Klick auf die Überschrift. Die Änderung gilt sofort – ohne Neustart – und wird gespeichert.

| eingeklappt (Standard) | ausgeklappt |
|---|---|
| ![Einstellungen, Sprachliste eingeklappt](docs/images/einstellungen.png) | ![Einstellungen, Sprachliste ausgeklappt](docs/images/einstellungen-sprachen.png) |

Verfügbar: **Deutsch** (Standard), Englisch, Mandarin (vereinfachtes Chinesisch), Hindi, Spanisch,
Französisch, Arabisch (Hocharabisch), Bengali, Portugiesisch, Russisch und Urdu. Jede Sprache steht
in der Liste in ihrer eigenen Schrift, ergänzt um den Namen in der aktuell eingestellten Sprache.
Bei Arabisch und Urdu wird das ganze Fenster gespiegelt (rechts nach links).

| Arabisch (rechts nach links) | Englisch |
|---|---|
| ![Arabische Oberfläche](docs/images/hauptfenster-ar.png) | ![Englische Oberfläche](docs/images/hauptfenster-en.png) |

<details>
<summary>Weitere Sprachen: Chinesisch, Hindi, Russisch, Urdu</summary>

![Chinesisch, Hindi, Russisch, Urdu](docs/images/sprachen.png)
</details>

Die Sprache der Oberfläche bestimmt auch die Beschriftungen in TXT und PDF
(„Sprecher 1“, „Speaker 1“, „Locuteur 1“ …). Der transkribierte Text bleibt in der Sprache der Aufnahme.

## Aufnahmesprachen und Modelle

| Modell | Größe | Empfehlung |
|---|---|---|
| `large-v3` | 3,1 GB | beste Qualität – mit GPU |
| `large-v3-turbo` | 1,6 GB | sehr gut und deutlich schneller |
| **Lëtzebuergesch · large-v3-turbo (ZLS)** | 1,6 GB | **Luxemburgisch** |
| `medium` | 1,5 GB | ausgewogen |
| `small` | 485 MB | schnell, gute Qualität – auf reiner CPU |
| `base`, `tiny` | 145 / 75 MB | sehr schnell, zum Testen |

Jedes Modell wird beim ersten Gebrauch einmalig heruntergeladen (Fortschritt in Prozent) und liegt
danach in `%LOCALAPPDATA%\Transkriptor (W01 V2)\models`. Ab dann funktioniert alles offline.

**Deutsch, Französisch, Englisch** werden von Whisper sehr gut erkannt; bei „Automatisch erkennen“
bestimmt das Programm die Sprache je Datei.

**Luxemburgisch** ist für das Standard-Whisper eine „kleine“ Sprache: Die automatische Erkennung hält
es oft für Deutsch, und das Ergebnis ist eher Lautschrift. Deshalb wählt das Programm bei
„Luxemburgisch“ automatisch das Modell des [Zenter fir d'Lëtzebuerger Sprooch](https://huggingface.co/ZLSCompLing/Whisper-Large-V3-Turbo-Luxembourgish-fp16)
(auf ca. 75 Stunden Luxemburgisch nachtrainiert, MIT-Lizenz). Im Test:

| Modell | Ergebnis für „Moien, dëst ass en Test op Lëtzebuergesch. Mir kucken, ob d'Transkriptioun funktionéiert.“ |
|---|---|
| Standard `small` | „Mujun dost asen testob lütsebojish, mei koken ob transcriptja unfunktioneyad.“ |
| ZLS-Modell | „Moien, dëst ass en Test op Lëtzebuergesch. Mir koken, ob d'Transkriptioun fonctionéiert.“ |

Das ZLS-Modell „luxemburgisiert“ allerdings auch deutsche Passagen – für überwiegend deutsche
oder französische Aufnahmen besser `large-v3` mit der passenden Sprache verwenden.

## Ausgabe

Dateiname = Name der Quelldatei (`Besprechung.mp4` → `Besprechung.txt` / `Besprechung.pdf`).
Existiert die Datei schon, entsteht `Besprechung (2).txt` usw. – nichts wird überschrieben.

**TXT** (UTF-8) – ideal für die Weiterverarbeitung, z. B. mit einer KI:

```text
Transkription: Projektbesprechung.mp4
Erstellt: 2026-12-09 05:46
Sprache: Deutsch (de)
Modell: small · CPU
Dauer: 00:00:30
Sprecher: 2

[00:00:00] Sprecher 1: Guten Morgen, ich möchte heute kurz über den Zeitplan für das neue Projekt sprechen.

[00:00:05] Sprecher 2: Gerne.
[00:00:06] Sprecher 2: Wir haben noch nicht entschieden, ob die Präsentation am Dienstag oder am Donnerstag stattfindet.

[00:00:12] Sprecher 1: Ich würde den Donnerstag vorschlagen, weil der große Raum dann frei ist.
```

Ohne Zeitstempel entstehen Absätze je Sprecher bzw. je Sprechpause.

**PDF** (A4) – mit eingebetteten Schriften für alle Schriftsysteme, Seitenzahlen, Sprecher fett,
Zeitstempel grau. Ligaturen sind abgeschaltet, damit kopierter Text exakt bleibt.

<p align="center"><img src="docs/images/beispiel-pdf.png" width="560" alt="Ausschnitt einer PDF-Ausgabe"></p>

## GPU-Beschleunigung (NVIDIA)

Ohne Zusatz läuft alles auf der CPU. Für NVIDIA-Grafikkarten (z. B. RTX 3090):

1. **Einstellungen → GPU-Beschleunigung → GPU-Paket herunterladen.** Das Programm lädt die
   offiziellen NVIDIA-Bibliotheken cuBLAS 12 und cuDNN 9 von PyPI (einmalig ca. 1,3 GB),
   prüft sie per SHA-256 und entpackt nur die benötigten DLLs.
2. Danach prüft es die GPU automatisch in einem eigenen Prozess („Status: bereit – NVIDIA GeForce RTX 3090“).
3. **Rechenwerk: Automatisch** nutzt dann die GPU (float16, Stapelverarbeitung mit 16 Abschnitten).

Voraussetzung ist ein aktueller NVIDIA-Treiber. Scheitert die GPU, fällt das Programm auf die CPU
zurück und meldet das im Protokoll.

## Datenschutz

- Die Verarbeitung erfolgt **vollständig lokal**. Audio, Video und Texte verlassen den Computer nicht.
- Netzwerkzugriffe gibt es nur zum Herunterladen von Modellen (`huggingface.co`) und – auf
  Wunsch – des GPU-Pakets (`pypi.org`). Telemetrie ist abgeschaltet.
- Es werden **keine Protokolldateien** geschrieben; das Protokoll existiert nur im Fenster.
- Gespeichert werden nur die Einstellungen (`%APPDATA%\Transkriptor (W01 V2)\settings.json`:
  Oberflächensprache, zuletzt gewählte Optionen, Zielordner, Ergebnis der GPU-Prüfung) sowie Modelle
  und GPU-Paket in `%LOCALAPPDATA%\Transkriptor (W01 V2)`.
- PDF-Metadaten enthalten Titel und Programmnamen, aber keinen Benutzernamen.

## Technik

```mermaid
flowchart LR
    A["Audio / Video<br/>mp3 · aac · mp4 · mkv · webm …"] --> B["PyAV (FFmpeg)<br/>16 kHz Mono"]
    B --> C["Silero VAD<br/>Sprachabschnitte"]
    C --> D["Whisper<br/>faster-whisper / CTranslate2<br/>CPU int8 · GPU float16"]
    B --> E["Sprechererkennung<br/>pyannote-Segmentierung + WeSpeaker<br/>sherpa-onnx"]
    D --> F["Wort ↔ Sprecher<br/>Zuordnung und Glättung"]
    E --> F
    F --> G["TXT"]
    F --> H["PDF (Qt)"]
```

| Baustein | Umsetzung |
|---|---|
| Oberfläche | Qt 6 über PySide6; nativer Windows-11-Stil; Live-Umschaltung von 11 Sprachen, RTL |
| Prozessmodell | Oberfläche startet pro Auftrag einen Arbeitsprozess; Meldungen als JSON-Zeilen; Abbrechen beendet den Prozess |
| Audio | eigener Decoder auf Basis von PyAV (enthält FFmpeg), defekte Pakete werden übersprungen |
| Spracherkennung | faster-whisper 1.2 / CTranslate2 4.9; CPU int8, GPU float16 mit Batched Inference |
| Sprechererkennung | sherpa-onnx 2.0 mit pyannote segmentation-3.0 und WeSpeaker ResNet34-LM; Zuordnung auf Wortebene |
| PDF | QTextDocument + QPdfWriter, eingebettete Schriften |
| Installer | eingebettetes Python 3.12, schlanker C-Starter (`Transkriptor.exe`), NSIS; Cross-Build unter Linux |

Ausführliche technische Beschreibung (Ablauf, Parameter, Protokoll, Build, Tests):
**[docs/TECHNIK.md](docs/TECHNIK.md)**.

### Projektstruktur

```text
src/transkriptor/        Programm
  app.py                 Oberfläche (Hauptfenster, Einstellungen, GPU-Dialog)
  worker.py              Arbeitsprozess (Auftrag ausführen, JSON-Meldungen)
  engine.py              Audio lesen, Whisper, Sprechererkennung, Zeilen bilden
  export.py              TXT- und PDF-Ausgabe
  gpu.py                 GPU-Paket (Download, Prüfung), GPU-Test
  i18n.py                Übersetzungen der 11 Oberflächensprachen
  settings.py, paths.py  Einstellungen und Speicherorte
installer/               Windows-Build: build_windows.sh, NSIS-Skript, C-Starter
tools/                   Testdateien, Oberflächentest, Paketprüfung, Bildschirmfotos, Symbol
docs/                    Technik, Kurzanleitung, Bilder
```

## Aus dem Quellcode starten und selbst bauen

**Unter Windows aus dem Quellcode** (Python 3.12, 64 Bit):

```bat
install.bat     :: legt .venv an und installiert requirements.txt
start.bat       :: startet das Programm
```

**Installer bauen** (unter Linux, z. B. Ubuntu 24.04):

```bash
sudo apt install nsis gcc-mingw-w64-x86-64 binutils-mingw-w64-x86-64 curl unzip
pip install huggingface-hub
bash installer/build_windows.sh        # -> dist/Transkriptor-W01-V2-Setup-2.0.0-x64.exe
pip install pefile && python tools/check_windows_bundle.py build/windows/stage
```

**Tests** (unter Linux, ohne Bildschirm):

```bash
pip install -r requirements-dev.txt
python tools/make_test_media.py testmedia          # synthetische Stimmen, mp3/aac/mp4/mkv/webm
python tools/gui_smoke_test.py testmedia tiny       # 72 Prüfungen inkl. echtem Transkriptionslauf
```

## Bekannte Grenzen

- **Luxemburgisch** bleibt schwieriger als DE/FR/EN; Aufnahmen mit häufigem Sprachwechsel
  (LB/FR/DE) werden vom ZLS-Modell eher ins Luxemburgische gezogen.
- **Sprechererkennung** ist eine Schätzung: Überlappendes Sprechen, sehr kurze Einwürfe oder
  ähnliche Stimmen können falsch zugeordnet werden. Eine feste Sprecheranzahl hilft.
- Whisper erfindet gelegentlich Floskeln in Stille am Ende einer Aufnahme (z. B. „Vielen Dank.“).
- Der Installer ist **nicht signiert** (SmartScreen-Hinweis beim ersten Start).
- Die Übersetzungen in Chinesisch, Hindi, Spanisch, Arabisch, Bengali, Portugiesisch, Russisch
  und Urdu wurden mit KI-Unterstützung erstellt – Korrekturen sind willkommen (`src/transkriptor/i18n.py`).
- Die Bildschirmfotos wurden automatisiert unter Linux erzeugt (Qt-Stil „Fusion“); unter
  Windows 11 erscheint das Programm im nativen Windows-11-Stil.

## Lizenz

Herausgeber: [dddddeerfs](https://github.com/dddddeerfs) · [MIT](LICENSE). Enthaltene und heruntergeladene Komponenten (Whisper-Modelle, Qt, FFmpeg,
sherpa-onnx, pyannote, WeSpeaker, NVIDIA-Bibliotheken u. a.) stehen unter ihren eigenen Lizenzen –
siehe [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Änderungen: [CHANGELOG.md](CHANGELOG.md).
