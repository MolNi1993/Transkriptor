<p align="center">
  <img src="docs/icon.png" width="112" alt="App-Symbol von Transkriptor">
</p>

<h1 align="center">Transkriptor</h1>

<p align="center">
  <b>Audio und Video in Text umwandeln – lokal unter Windows 11, mit Whisper auf CPU oder NVIDIA-Grafikkarte</b><br>
  Zeitstempel · Sprechererkennung · TXT und PDF · Luxemburgisch · 11 Oberflächensprachen · Android-Fernbedienung · keine Cloud
</p>

<p align="center">
  <a href="LICENSE"><img alt="Lizenz: MIT" src="https://img.shields.io/badge/License-MIT-blue"></a>
  <img alt="Windows 11 x64" src="https://img.shields.io/badge/Windows-11%20x64-0078D4">
  <a href="../../releases/latest"><img alt="Version 3.0.0" src="https://img.shields.io/badge/Version-3.0.0-success"></a>
  <img alt="Internet: nur zum Laden der Modelle" src="https://img.shields.io/badge/Internet-model%20download%20only-lightgrey">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.fr.md">Français</a> ·
  <b>Deutsch</b> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh.md">中文</a> ·
  <a href="README.hi.md">हिन्दी</a>
</p>

---

Transkriptor macht aus Aufnahmen Text: Besprechungen, Interviews, Vorlesungen, Sprachnotizen, Videos. Alles wird **auf dem eigenen Rechner**
berechnet. Es gibt keine Cloud, kein Konto und keine Telemetrie. Das Internet wird nur gebraucht, um ein Sprachmodell einmalig herunterzuladen.

Das Ergebnis ist eine TXT- oder PDF-Datei, auf Wunsch mit Zeitstempeln und getrennten Sprechern. Der schlichte Aufbau der TXT-Datei eignet sich
gut zur Weiterverarbeitung, zum Beispiel mit einem KI-Assistenten.

**Download:** Der Installer liegt auf der [Releases-Seite](../../releases/latest). Benötigt Windows 11 (64 bit); eine NVIDIA-Grafikkarte ist optional.

## Bildschirmfotos

![Hauptfenster nach einem Durchlauf](docs/images/de/main.png)

| Laufende Transkription | PDF-Ausgabe |
|---|---|
| ![Laufende Transkription](docs/images/de/running.png) | ![PDF-Ausgabe](docs/images/de/pdf.png) |

| Fernzugriff mit dem Handy | Sprachauswahl beim ersten Start |
|---|---|
| ![Fernzugriff mit dem Handy](docs/images/de/remote.png) | ![Sprachauswahl beim ersten Start](docs/images/de/first-start.png) |

| Einstellungen | Einstellungen: Liste der Sprachen |
|---|---|
| ![Einstellungen](docs/images/de/settings.png) | ![Einstellungen: Liste der Sprachen](docs/images/de/settings-languages.png) |

> Die Bilder erzeugt `tools/screenshots.py` unter Windows 11 direkt aus der Oberfläche, mit erfundenen Beispieldateien, Pfaden, Zeiten und
> Adressen.

## Inhalt

- [Funktionen](#funktionen)
- [Geschwindigkeit](#geschwindigkeit)
- [Installation](#installation)
- [Bedienung](#bedienung)
- [Sprachen der Aufnahme und Modelle](#sprachen-der-aufnahme-und-modelle)
- [Ausgabe](#ausgabe)
- [GPU-Beschleunigung](#gpu-beschleunigung)
- [Fernbedienung mit dem Handy](#fernbedienung-mit-dem-handy)
- [Datenschutz](#datenschutz)
- [Technik](#technik)
- [Aus dem Quellcode bauen](#aus-dem-quellcode-bauen)
- [Projektstruktur](#projektstruktur)
- [Lizenz und Drittanbieter-Komponenten](#lizenz-und-drittanbieter-komponenten)
- [Bekannte Grenzen](#bekannte-grenzen)

## Funktionen

- **Eingabe:** mp3, aac, m4a, wav, flac, ogg, opus, wma, amr und mp4, mkv, webm, mov, avi, m4v, ts, 3gp; einzelne Dateien, ganze Ordner, Ziehen und Ablegen
- **Sprachen der Aufnahme:** Deutsch, Französisch, Englisch, Luxemburgisch und automatische Erkennung
- **Luxemburgisch mit eigenem Modell** des *Zenter fir d'Lëtzebuerger Sprooch* (ZLS), das automatisch gewählt wird
- **Zeitstempel** `[HH:MM:SS]` je Abschnitt, optional
- **Sprechererkennung** („Sprecher 1“, „Sprecher 2“ …) ohne Konto und ohne Zugangsschlüssel; Anzahl automatisch oder fest (2–10)
- **Ausgabe** als TXT, PDF oder beides; vorhandene Dateien werden nie überschrieben
- **Warteschlange:** eigener Zustand je Datei, Pause und Fortsetzen, Abbrechen; eine defekte Datei hält die anderen nicht auf
- **CPU oder NVIDIA-Grafikkarte:** GPU-Paket per Knopfdruck, automatische Prüfung, sonst rechnet die CPU
- **Fernbedienung:** Aufnahmen vom Android-Handy senden und die fertigen Texte dort lesen
- **11 Oberflächensprachen,** Auswahl beim ersten Start; Arabisch und Urdu von rechts nach links
- **Offline** nach dem ersten Modell-Download, keine Protokolldateien

## Geschwindigkeit

Gemessen mit dem installierten Programm unter Windows 11: eine Aufnahme von 10 Minuten und 10 Sekunden, zwei Sprecher, Zeitstempel und
Sprechererkennung eingeschaltet.

| Modell und Hardware | Zeit insgesamt | davon Transkription |
|---|---|---|
| `large-v3` auf einer NVIDIA GeForce RTX 3090 | 1 min 36 s | 44 s |
| `small` auf einem 12-Kern-Prozessor, ohne Grafikkarte | 2 min 51 s | 2 min |

Das Laden des Modells dauert je Durchlauf einige Sekunden zusätzlich. Die Sprechererkennung rechnet immer auf der CPU.

## Installation

1. **`Transkriptor-v3.0.0-Setup.exe`** von der [Releases-Seite](../../releases/latest) herunterladen und starten.
2. Das Programm wird für den angemeldeten Benutzer ohne Adminrechte nach `%LOCALAPPDATA%\Programs\Transkriptor` installiert, mit Verknüpfungen
   im Startmenü und auf dem Desktop. Das Setup richtet sich nach der Sprache von Windows (9 Sprachen, sonst Englisch).
3. Beim ersten Start die Sprache der Oberfläche wählen.

Python, FFmpeg und alles Weitere ist enthalten. Der Installer ist nicht signiert. Windows SmartScreen meldet deshalb eventuell „Der Computer wurde
durch Windows geschützt“: *Weitere Informationen → Trotzdem ausführen*. Die SHA-256-Prüfsummen stehen im Release in `SHA256SUMS.txt`.

**Update von Version 2:** Der Installer entfernt Version 2. Einstellungen, Modelle und GPU-Paket werden beim ersten Start übernommen.

Deinstallieren unter *Windows-Einstellungen → Apps*. Dabei wird gefragt, ob auch Modelle und Einstellungen gelöscht werden sollen.

## Bedienung

1. Dateien in das Fenster ziehen oder **Hinzufügen …** klicken.
2. Sprache der Aufnahme, Modell und Ausgabe wählen; bei Bedarf Zeitstempel und Sprechererkennung einschalten.
3. Einen Zielordner wählen oder das Feld leer lassen, dann liegt das Ergebnis neben der Originaldatei.
4. **Transkription starten** klicken. Fortschrittsbalken und Protokoll zeigen den Stand; fertige Dateien bekommen ein Häkchen.

Die zuletzt gewählten Optionen bleiben erhalten. Die Sprache der Oberfläche lässt sich jederzeit unter *Einstellungen → Sprache der
Benutzeroberfläche* ändern und wechselt sofort. Sie bestimmt auch die Beschriftungen in der Ausgabe („Sprecher 1“, „Speaker 1“ …); der
transkribierte Text bleibt in der Sprache der Aufnahme.

## Sprachen der Aufnahme und Modelle

| Modell | Größe | Geeignet für |
|---|---|---|
| `large-v3` | 3,1 GB | beste Qualität, mit Grafikkarte |
| `large-v3-turbo` | 1,6 GB | sehr gut und deutlich schneller |
| Lëtzebuergesch · `large-v3-turbo` (ZLS) | 1,6 GB | Luxemburgisch |
| `medium` | 1,5 GB | ausgewogen |
| `small` | 485 MB | gute Qualität ohne Grafikkarte |
| `base`, `tiny` | 145 / 75 MB | zum Ausprobieren |

Jedes Modell wird beim ersten Gebrauch einmalig nach `%LOCALAPPDATA%\Transkriptor\models` geladen. Modelle, die ein anderes Programm schon über
Hugging Face geladen hat, werden mitbenutzt.

Das normale Whisper kommt mit **Luxemburgisch** schlecht zurecht: Es hält die Sprache oft für Deutsch und schreibt nach Gehör. Sobald
„Luxemburgisch“ gewählt ist, nutzt Transkriptor deshalb das vom
[ZLS](https://huggingface.co/ZLSCompLing/Whisper-Large-V3-Turbo-Luxembourgish-fp16) nachtrainierte Modell:

| Modell | Ergebnis für „Moien, dëst ass en Test op Lëtzebuergesch. Mir kucken, ob d'Transkriptioun funktionéiert.“ |
|---|---|
| normales `small` | „Mujun dost asen testob lütsebojish, mei koken ob transcriptja unfunktioneyad.“ |
| ZLS | „Moien, dëst ass en Test op Lëtzebuergesch. Mir koken, ob d'Transkriptioun fonctionéiert.“ |

Für Aufnahmen, die überwiegend deutsch oder französisch sind, ist `large-v3` mit der passenden Sprache die bessere Wahl.

## Ausgabe

Aus `Besprechung.mp4` wird `Besprechung.txt` und/oder `Besprechung.pdf`. Gibt es die Datei schon, heißt die neue `Besprechung (2).txt`.

```text
Transkription: Besprechung.mp4
Erstellt: 2026-12-22 14:30
Sprache: Deutsch (de)
Modell: large-v3 · GPU
Dauer: 00:00:40
Sprecher: 2

[00:00:00] Sprecher 1: Guten Morgen, ich möchte heute kurz über den Zeitplan für das neue Projekt sprechen.

[00:00:06] Sprecher 2: Gerne. Wir haben noch nicht entschieden, ob die Präsentation am Dienstag oder am Donnerstag stattfindet.
```

TXT-Dateien sind UTF-8. PDF-Dateien sind A4 mit eingebetteten Schriften für alle Schriftsysteme und Seitenzahlen; Ligaturen sind aus, damit
kopierter Text exakt bleibt.

## GPU-Beschleunigung

Ohne weitere Schritte rechnet die CPU. Für eine NVIDIA-Grafikkarte:

1. *Einstellungen → GPU-Beschleunigung → GPU-Paket herunterladen*. Transkriptor lädt cuBLAS 12 und cuDNN 9 von NVIDIA über PyPI (einmalig etwa
   1,3 GB) und prüft sie per SHA-256.
2. Danach prüft das Programm die Grafikkarte in einem eigenen Prozess und meldet „Status: bereit – …“.
3. Mit *Rechenwerk: Automatisch* wird ab dann die Grafikkarte benutzt.

Nötig ist ein aktueller NVIDIA-Treiber. Fällt die Grafikkarte aus, übernimmt die CPU; das steht dann im Protokoll.

## Fernbedienung mit dem Handy

Die Android-App [Transkriptor Remote](https://github.com/MolNi1993/Transkriptor-Remote) sendet Aufnahmen aus Diktiergerät, Galerie oder WhatsApp
an den PC, steuert die Transkription und zeigt die fertigen Texte. Zu Hause läuft die Verbindung direkt über WLAN, unterwegs über Tailscale, ohne
Portfreigabe.

1. Am PC *Einstellungen → Fernzugriff (Android)* öffnen und *Fernzugriff einschalten* ankreuzen.
2. *Windows-Firewall freigeben* klicken und die Windows-Abfrage bestätigen.
3. *QR-Code anzeigen* klicken und den Code in der App scannen.

Der Fernzugriff ist ab Werk aus, verschlüsselt und auf gekoppelte Geräte beschränkt. Einzelheiten: [docs/FERNZUGRIFF.md](docs/FERNZUGRIFF.md).

## Datenschutz

- Audio, Video und Texte werden nur auf dem eigenen Rechner verarbeitet.
- Transkriptor geht nur ins Netz, um Modelle (`huggingface.co`) und auf Wunsch das GPU-Paket (`pypi.org`) zu laden. Die Telemetrie der
  Bibliotheken ist abgeschaltet.
- Es werden keine Protokolldateien geschrieben; das Protokoll gibt es nur im Fenster.
- Gespeichert werden die Einstellungen (`%APPDATA%\Transkriptor`) und in `%LOCALAPPDATA%\Transkriptor` Modelle, GPU-Paket und die Daten für den
  Fernzugriff.
- Die Metadaten der PDF-Dateien enthalten Titel und Programmname, aber keinen Benutzernamen.

## Technik

```mermaid
flowchart LR
    A["Audio / Video"] --> B["PyAV + FFmpeg<br/>16 kHz mono"]
    B --> C["Silero VAD<br/>Sprachabschnitte"]
    C --> D["Whisper<br/>faster-whisper / CTranslate2<br/>CPU int8 · GPU float16"]
    B --> E["Sprechererkennung<br/>pyannote + WeSpeaker<br/>sherpa-onnx"]
    D --> F["Zuordnung<br/>Wort ↔ Sprecher"]
    E --> F
    F --> G["TXT · PDF"]
```

| Teil | Umsetzung |
|---|---|
| Oberfläche | Qt 6 (PySide6), Aussehen von Windows 11, Sprachwechsel ohne Neustart |
| Prozesse | die Transkription läuft in einem eigenen Prozess; Meldungen als JSON-Zeilen; Pause hält den Prozess an, Abbrechen beendet ihn |
| Audio lesen | PyAV mit einem eigenen, schlanken FFmpeg; defekte Pakete werden übersprungen |
| Spracherkennung | faster-whisper 1.2 / CTranslate2 4.9, gebündelte Berechnung auf der Grafikkarte |
| Sprechererkennung | sherpa-onnx 2.0 mit pyannote segmentation-3.0 und WeSpeaker ResNet34-LM, Zuordnung Wort für Wort |
| Fernzugriff | HTTPS-Server aus der Python-Standardbibliothek, fest hinterlegtes Zertifikat, Kopplung per QR-Code |
| Installer | eingebettetes Python 3.12, kleiner C-Starter, NSIS; Cross-Build unter Linux |

Ausführlich: [docs/TECHNIK.md](docs/TECHNIK.md).

## Aus dem Quellcode bauen

**Unter Windows starten** (Python 3.12, 64 bit):

```bat
install.bat     :: legt .venv an und installiert requirements.txt
start.bat       :: startet das Programm
```

**Installer bauen** unter Linux, zum Beispiel Ubuntu 24.04:

```bash
sudo apt install nsis gcc-mingw-w64-x86-64 binutils-mingw-w64-x86-64 curl unzip git make nasm
pip install huggingface-hub pefile
installer/build_windows.sh       # -> dist/Transkriptor-v3.0.0-Setup.exe
python tools/check_windows_bundle.py build/windows/stage
```

Beim ersten Mal wird auch FFmpeg übersetzt (mit zwei Kernen etwa 10 Minuten).

**Tests** unter Linux, ohne Bildschirm:

```bash
pip install -r requirements-dev.txt
python tools/make_test_media.py testmedia        # synthetische Stimmen als mp3, aac, mp4, mkv, webm
python tools/gui_smoke_test.py testmedia tiny    # Oberfläche mit echter Transkription
python tools/remote_test.py                      # Fernzugriff von außen
```

## Projektstruktur

```text
src/transkriptor/        Programm
  app.py                 Hauptfenster, Einstellungen, erster Start
  runner.py              Warteschlange, Start, Pause und Abbruch des Arbeitsprozesses
  worker.py              Arbeitsprozess
  engine.py              Audio lesen, Whisper, Sprechererkennung
  export.py              TXT und PDF
  gpu.py                 GPU-Paket und GPU-Prüfung
  i18n.py                Texte in 11 Sprachen
  remote/                Fernzugriff: HTTPS-Server, Kopplung, Eingangsordner, Windows-Einstellungen
installer/               Windows-Build, FFmpeg-Build, NSIS-Skript, Starter
tools/                   Tests, Bildschirmfotos, Testaufnahmen
docs/                    technische Beschreibung, Fernzugriff, Bilder
licenses/                Lizenztexte mitgelieferter Bibliotheken
```

## Lizenz und Drittanbieter-Komponenten

Transkriptor ist freie Software unter der [MIT-Lizenz](LICENSE). Modelle, Qt, FFmpeg, NVIDIA-Bibliotheken und andere Komponenten behalten ihre
eigenen Lizenzen, siehe [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Das mitgelieferte FFmpeg ist ein LGPL-Build ohne GPL-Teile; sein
Quellcode liegt dem Release bei. Änderungen: [CHANGELOG.de.md](CHANGELOG.de.md).

## Bekannte Grenzen

- Luxemburgisch bleibt schwieriger als Deutsch, Französisch und Englisch. Bei Aufnahmen mit Sprachwechseln zieht das ZLS-Modell den Text in
  Richtung Luxemburgisch.
- Die Sprechererkennung ist eine Schätzung. Gleichzeitiges Sprechen, kurze Einwürfe oder ähnliche Stimmen können falsch zugeordnet werden; eine
  feste Sprecheranzahl hilft.
- Whisper erfindet bei Stille am Ende einer Aufnahme gelegentlich einen Satz („Vielen Dank.“).
- Die Übersetzungen der Oberfläche sind mit KI entstanden. Korrekturen sind willkommen (`src/transkriptor/i18n.py`).
- Unter Windows 10 nicht getestet.
