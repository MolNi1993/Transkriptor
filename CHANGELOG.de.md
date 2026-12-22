# Änderungen

[English](CHANGELOG.md) · **Deutsch**

## 3.0.0 – 2026-12-22

### Neu
- **Fernbedienung mit dem Handy:** Die Android-App [Transkriptor Remote](https://github.com/MolNi1993/Transkriptor-Remote) sendet Aufnahmen an den
  PC, steuert die Transkription und zeigt die fertigen Texte. Zu Hause direkt über WLAN, unterwegs über Tailscale. Ab Werk aus; einschalten und
  per QR-Code koppeln unter *Einstellungen → Fernzugriff (Android)*. Einzelheiten: [docs/FERNZUGRIFF.md](docs/FERNZUGRIFF.md).
- **Sprachauswahl beim ersten Start.** Das Setup richtet sich nach der Sprache von Windows (9 Sprachen).
- **Pause** und Fortsetzen.
- Jede Datei hat einen eigenen Zustand: „Transkription starten“ verarbeitet nur, was noch nicht fertig ist.
- Symbol im Infobereich, Start mit Windows, Schutz vor dem Energiesparmodus.
- Ein zweiter Programmstart holt das laufende Fenster nach vorn und übergibt seine Dateien.
- Modelle, die ein anderes Programm schon über Hugging Face geladen hat, werden mitbenutzt.
- Weitere Formate: amr, oga, 3gp.

### Geändert
- Das Programm heißt jetzt einfach „Transkriptor“. Einstellungen, Modelle und GPU-Paket von Version 2 werden beim ersten Start übernommen; der
  Installer entfernt Version 2.
- Sprache der Aufnahme nach der Installation: automatisch erkennen.
- Die Fensterhöhe richtet sich nach Schrift und Skalierung (die Dateiliste überdeckte sonst die Knöpfe).

### Behoben
- **Lizenz des mitgelieferten FFmpeg:** Version 2.0.0 enthielt das FFmpeg der PyAV-Pakete mit x264 und x265 (GPL), in den Lizenzhinweisen stand aber
  LGPL. Version 3 enthält ein eigenes FFmpeg ohne GPL-Teile, mit Quellcode und richtigen Hinweisen.
- Chinesisch, Hindi und Bengali benutzen eine passende Windows-Schrift statt einer Mischung aus mehreren; Chinesisch auch in PDF-Dateien.
- Dunkles Windows-Design: Die Überschrift der ausgeklappten Sprachliste ist lesbar, und PDF-Dateien behalten ihre Trennlinie.

## 2.0.0 – 2026-12-09

### Neu
- **Oberfläche in 11 Sprachen**; Arabisch und Urdu von rechts nach links.
- **Windows-Installer** ohne Adminrechte; Python und FFmpeg müssen nicht mehr installiert werden.
- Neue Oberfläche auf Basis von Qt: Ziehen und Ablegen, Status je Datei, Tastenkürzel.
- **Sprechererkennung ohne Konto und ohne Zugangsschlüssel**, Anzahl automatisch oder fest, Zuordnung Wort für Wort.
- **Luxemburgisch:** Modell des Zenter fir d'Lëtzebuerger Sprooch (ZLS), wird automatisch gewählt.
- Modell **large-v3-turbo**.
- **GPU-Paket** per Knopfdruck, GPU-Prüfung in eigenem Prozess, gebündelte Berechnung auf der Grafikkarte.
- PDF-Ausgabe für alle Schriftsysteme, mit eingebetteten Schriften und Seitenzahlen.

### Geändert
- Vorhandene Ausgabedateien werden nie überschrieben.
- Die Transkription läuft in einem eigenen Prozess: Abbrechen wirkt sofort, eine defekte Datei hält den Stapel nicht auf.
- Keine Protokolldateien, keine Telemetrie.

## 1.0 – 2026-09-24
- Erste Version: Audio und Video zu TXT und PDF, Zeitstempel, optionale Sprechererkennung. Nicht auf GitHub veröffentlicht.
