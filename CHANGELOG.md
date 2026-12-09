# Änderungen

## 2.0.0 – Transkriptor (W01 V2) – 2026-12-09

### Neu
- **Sprache der Benutzeroberfläche** in den Einstellungen: Deutsch (Standard bei Installation),
  Englisch, Mandarin (vereinfachtes Chinesisch), Hindi, Spanisch, Französisch, Arabisch (Hocharabisch),
  Bengali, Portugiesisch, Russisch, Urdu. Die Sprachliste ist standardmäßig eingeklappt; die Umschaltung
  wirkt sofort und wird gespeichert. Arabisch und Urdu werden von rechts nach links dargestellt.
- Neuer Name: **Transkriptor (W01 V2)**.
- **Windows-Installer** (keine Python- oder FFmpeg-Installation mehr nötig), Benutzerinstallation ohne Adminrechte.
- Neue Oberfläche auf Basis von Qt (PySide6): Ziehen-und-Ablegen, Status je Datei, „Zielordner öffnen“, Tastenkürzel.
- **Sprechererkennung ohne Hugging-Face-Konto und ohne Token** (sherpa-onnx; Modelle im Installer enthalten),
  läuft auf der CPU; Anzahl der Sprecher automatisch oder fest; Zuordnung auf Wortebene.
- **Luxemburgisch:** Modell des Zenter fir d'Lëtzebuerger Sprooch (ZLS), wird bei „Luxemburgisch“ automatisch gewählt.
- Modell **large-v3-turbo**.
- **GPU-Paket** (cuBLAS 12, cuDNN 9) per Knopfdruck, GPU-Prüfung in eigenem Prozess, Batched Inference auf der GPU.
- Fortschritt beim Modell-Download in Prozent.

### Geändert
- Audio wird direkt über PyAV gelesen – **FFmpeg muss nicht mehr installiert werden**.
- PDF-Ausgabe über Qt: alle Schriftsysteme, eingebettete Schriften, Seitenzahlen, keine Ligaturen.
- Vorhandene Ausgabedateien werden nie überschrieben („Name (2).txt“).
- Whisper-Abschnitte, die mitten im Satz getrennt wurden, werden zusammengeführt.
- Transkription läuft in einem eigenen Arbeitsprozess: „Abbrechen“ wirkt sofort, Abstürze nativer
  Bibliotheken beenden nicht mehr das Hauptfenster, eine fehlerhafte Datei bricht den Stapel nicht ab.
- Keine Protokolldateien, keine Telemetrie; personenbezogene Angaben aus Quellcode und Dokumentation entfernt.

### Behoben
- Der Hintergrund-Thread überschrieb die interne Methode `Thread._stop` (V1).
- Unsichere temporäre Dateien (`tempfile.mktemp`) ersetzt.
- Inkompatibilität von `faster_whisper.decode_audio` mit PyAV 19 umgangen (eigener Decoder).
- Größenangabe für large-v3 korrigiert (ca. 3,1 GB statt 1,5 GB).

## 1.0 – Transkriptor (W01 V1) – 2026-09-24
- Erste Version: Tkinter-Oberfläche, faster-whisper, TXT/PDF, Zeitstempel, optionale Sprechererkennung mit pyannote.
