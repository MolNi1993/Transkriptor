# Fernzugriff (seit Version 3)

[English](REMOTE-ACCESS.md) · **Deutsch**

Die Android-App [Transkriptor Remote](https://github.com/MolNi1993/Transkriptor-Remote) steuert Transkriptor über das Netzwerk: Aufnahmen senden, Transkription starten,
pausieren und abbrechen, Einstellungen ändern, fertige Texte lesen und weitergeben. Der Fernzugriff ist **standardmäßig
ausgeschaltet** (*Einstellungen → Fernzugriff (Android)*).

## Zwei Wege

| Weg | Wann | Voraussetzung |
|---|---|---|
| WLAN/Heimnetz | Handy und PC im selben Netz | keine |
| Tailscale | unterwegs, ohne Portfreigabe im Router | Tailscale auf PC und Handy, gleiches Konto |

Beide Wege lassen sich einzeln abschalten. Die App prüft alle bekannten Adressen gleichzeitig, bevorzugt das Heimnetz
und wechselt bei Netzänderungen selbst. Anfragen aus dem Internet (öffentliche Absenderadressen) trennt der Server vor
dem Verbindungsaufbau.

Läuft auf dem PC ein weiteres VPN (z. B. NordVPN), kann es beide Wege blockieren. Abhilfe: Zugriff auf das lokale Netz
erlauben und Tailscale vom VPN ausnehmen (Split Tunneling). Android erlaubt nur ein aktives VPN gleichzeitig.

## Sicherheit

* **Kopplung:** Der QR-Code enthält Adressen, Port, Fingerabdruck des Zertifikats und einen Einmalcode (128 Bit,
  5 Minuten, eine Kopplung). Nach 10 falschen Codes wird die Kopplung geschlossen.
* **Verschlüsselung:** TLS 1.2/1.3 mit selbst erzeugtem Zertifikat (`remote\cert.pem`). Die App akzeptiert
  ausschließlich das Zertifikat mit dem Fingerabdruck aus dem QR-Code.
* **Zugangsschlüssel:** je Gerät 256 Bit; auf dem PC liegt nur der SHA-256-Hash (`remote\devices.json`). Entfernte
  Geräte sind sofort gesperrt. Nach 30 ungültigen Schlüsseln in 5 Minuten wird die Adresse gebremst.
* **Aufnahmen:** landen in einem eigenen Eingangsordner (`inbox`) und werden gelöscht, sobald der Eintrag aus der Liste
  entfernt wird, spätestens beim nächsten Programmstart. Ausnahme: was noch nicht transkribiert ist, bleibt erhalten.
* **Abrufbar** sind nur Transkripte, die Transkriptor bei eingeschaltetem Fernzugriff erstellt hat
  (`remote\transcripts.json`, höchstens 300), angesprochen über Schlüssel statt über Pfade. Andere Dateien im Zielordner
  sind nicht erreichbar.
* **Firewall:** *Windows-Firewall freigeben* legt eine Regel nur für dieses Programm an, beschränkt auf das eigene
  Subnetz und `100.64.0.0/10` (Tailscale).

## Aufbau

```
Android-App ──HTTPS──► remote/server.py ──Hub──► remote/bridge.py ──Signal──► GUI-Thread (runner.py, Einstellungen)
```

Der Server (nur Python-Standardbibliothek) läuft in eigenen Threads und kennt die Oberfläche nicht. `bridge.py` bildet
alle 0,4 s den Zustand ab und führt Befehle im GUI-Thread aus. Vom Handy gestartete Läufe öffnen am PC kein
Meldungsfenster. Ohne eingestellten Zielordner landen Texte zu Aufnahmen vom Handy in `Dokumente\Transkriptor`.

Ein Lauf fasst Aufnahmen mit gleichen Vorgaben (Sprache, Modell, Sprechererkennung) in einem Arbeitsprozess zusammen,
damit das Modell nur einmal geladen wird. Was währenddessen eintrifft, startet direkt danach.

## Schnittstelle (Version 1)

Basis: `https://<adresse>:47867/api/v1`, JSON, `Authorization: Bearer <Zugangsschlüssel>`.

| Aufruf | Zweck |
|---|---|
| `GET /hello` | Erkennung (ohne Schlüssel): `app` (`transkriptor`), `api`, `server_id` |
| `POST /pair` | `{code, device}` → `{token}` (ohne Schlüssel) |
| `POST /unpair` | Kopplung aufheben |
| `GET /state?since=<rev>&wait=<s>` | Zustand; wartet bis zu 25 s auf eine Änderung |
| `GET /upload?id=&name=&size=` | Wird die Aufnahme angenommen, und wie viele Bytes sind schon da? |
| `POST /upload?id=&name=&offset=&size=&start=0/1&language=&diarize=0/1` | Aufnahme (ab `offset`) als Rohdaten |
| `POST /action/<name>` | `start`, `restart_all`, `pause`, `resume`, `cancel_current`, `cancel_all`, `clear_finished` |
| `POST /items/<id>/remove`, `/retry` | Eintrag entfernen, erneut transkribieren |
| `POST /settings` | `rec_language`, `model`, `device`, `out_format`, `timestamps`, `diarize`, `num_speakers` |
| `GET /library` | fertige Transkripte mit ihren Dateien |
| `GET /files/<schlüssel>` | TXT oder PDF, mit `Range` |

Fehler: HTTP-Status und `{"error": "<code>"}`, z. B. `not_paired`, `route_disabled`, `busy`, `empty`, `all_done`,
`item_active`, `unsupported_type`, `too_large`, `disk_full`, `app_busy`.

## Tests

* `python tools/remote_test.py` – Server von außen, mit echtem Hauptfenster und Attrappe statt Whisper
* `python tools/remote_exe_test.py …` – installiertes Programm mit echter Transkription
* `python tools/remote_demo.py <ordner>` – Gegenstelle für die Tests der Android-App
