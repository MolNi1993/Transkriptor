# Änderungen

[English](CHANGELOG.md) · **Deutsch**

## 3.0.0 für Linux – 2026-12-23

Erste Version für Linux, mit denselben Funktionen wie Version 3.0.0 für Windows.

- **Zwei Pakete:** AppImage für alle verbreiteten Distributionen (glibc 2.34 oder neuer) und .deb für Debian, Ubuntu und Linux Mint. Python, ein
  FFmpeg ohne GPL-Teile und Schriften für alle Oberflächensprachen sind enthalten.
- **GPU-Paket:** Unter Linux wird nur cuBLAS gebraucht, etwa 0,6 GB statt 1,3 GB.
- **Fernzugriff:** gibt ufw oder firewalld auf Knopfdruck frei, nur für das eigene Netz und Tailscale; startet bei der Anmeldung; verhindert den
  Bereitschaftsmodus über systemd. Netze von Containern und virtuellen Maschinen erscheinen nicht mehr im QR-Code.
- X11 und Wayland, helles und dunkles Aussehen der Arbeitsumgebung, „Öffnen mit“ für Audio- und Videodateien.
- Der Arbeitsprozess endet zusammen mit dem Programm, auch wenn dieses abstürzt oder die Transkription angehalten ist.
- Dateinamen, die kein gültiges UTF-8 sind, werden verarbeitet.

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
