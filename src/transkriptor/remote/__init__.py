"""Fernzugriff: gekoppelte Geräte (Android-App) steuern die Warteschlange über das Netzwerk.

* ``netinfo``  – eigene Adressen (Heimnetz, Tailscale) und Einordnung von Gegenstellen
* ``certs``    – selbst erzeugtes TLS-Zertifikat; die App prüft dessen Fingerabdruck (aus dem QR-Code)
* ``store``    – gekoppelte Geräte (gespeichert wird nur der Hash des Zugangsschlüssels)
* ``inbox``    – Eingangsordner für gesendete Aufnahmen, fortsetzbare Übertragungen
* ``history``  – Liste der fertigen Transkripte
* ``server``   – HTTPS-Server (nur Standardbibliothek), läuft in eigenen Threads
* ``bridge``   – Verbindung zur Oberfläche: Zustand abbilden, Befehle im GUI-Thread ausführen
* ``winconf``  – Windows: Firewall-Regel, Autostart, Wachhalten
* ``linuxconf`` – dasselbe für Linux (ufw/firewalld, XDG-Autostart, systemd-inhibit)
* ``system``   – wählt eines der beiden Module

Der Server ist standardmäßig ausgeschaltet. Schnittstelle: docs/FERNZUGRIFF.md
"""

API_VERSION = 1
PROTOCOL = "transkriptor"  # Kennung in GET /hello, unabhängig vom Namen der Ausgabe
