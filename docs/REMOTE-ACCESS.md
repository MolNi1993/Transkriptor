# Remote access (since version 3)

**English** · [Deutsch](FERNZUGRIFF.md)

The Android app [Transkriptor Remote](https://github.com/MolNi1993/Transkriptor-Remote) controls Transkriptor over the network: send
recordings, start, pause and cancel the transcription, change settings, read finished texts and pass them on. Remote access is **turned off by
default** (*Settings → Remote access (Android)*).

## Two routes

| Route | When | Requirement |
|---|---|---|
| Wi-Fi / home network | phone and PC in the same network | none |
| Tailscale | on the go, without port forwarding in the router | Tailscale on PC and phone, same account |

Each route can be turned off on its own. The app checks all known addresses at the same time, prefers the home network and switches by itself
when the network changes. Requests from the internet (public sender addresses) are dropped before a connection is established.

Another VPN on the PC (NordVPN, for example) can block both routes. Allow access to the local network in that VPN and exclude Tailscale from it
(split tunneling). Android allows only one active VPN at a time.

## Security

* **Pairing:** the QR code contains addresses, port, certificate fingerprint and a one-time code (128 bits, 5 minutes, one pairing). After 10
  wrong codes pairing is closed.
* **Encryption:** TLS 1.2/1.3 with a certificate generated on the PC (`remote/cert.pem`). The app accepts only the certificate whose fingerprint
  was in the QR code.
* **Access key:** 256 bits per device; the PC stores only its SHA-256 hash (`remote/devices.json`). Removed devices are locked out at once. After
  30 invalid keys within 5 minutes an address is throttled.
* **Recordings** go to a separate inbox folder (`inbox`) and are deleted as soon as the entry is removed from the list, at the latest when the
  program starts again. Recordings that have not been transcribed yet are kept.
* **Only transcripts** that Transkriptor created while remote access was on can be fetched (`remote/transcripts.json`, at most 300), addressed by
  keys instead of paths. Other files in the output folder cannot be reached.
* **Firewall (Windows):** *Allow through Windows Firewall* creates a rule for this program only, limited to the local subnet and `100.64.0.0/10`
  (Tailscale).
* **Firewall (Linux):** *Allow through the firewall* opens the port in ufw or firewalld for private networks (`192.168.0.0/16`, `10.0.0.0/8`,
  `172.16.0.0/12`, `169.254.0.0/16`) and `100.64.0.0/10`. The system asks for the administrator password (pkexec). If you change the port, open it
  again; the old rules are removed then. Without the button, with ufw for example:
  `sudo ufw allow proto tcp from 192.168.0.0/16 to any port 47867`. If neither ufw nor firewalld is active, nothing has to be opened.

## Linux

* **Start at login** creates `~/.config/autostart/io.github.molni1993.Transkriptor.desktop`.
* **Prevent sleep mode** holds a lock through `systemd-inhibit` while remote access is on. `systemd-inhibit --list` shows it.
* **Notification area:** GNOME needs the *AppIndicator* extension for it (Ubuntu includes it). Without it, *Minimize to the notification area* is
  greyed out, and a program started at login appears as a minimized window.

## Structure

```
Android app ──HTTPS──► remote/server.py ──Hub──► remote/bridge.py ──signal──► GUI thread (runner.py, settings)
```

The server uses only the Python standard library, runs in its own threads and does not know the user interface. `bridge.py` captures the state
every 0.4 s and runs commands in the GUI thread. Runs started from the phone never open a message box on the PC. Without an output folder, texts
for recordings from the phone are saved in the folder `Transkriptor` in your documents.

A run puts recordings with the same settings (language, model, speaker detection) into one worker process, so the model is loaded only once.
Anything that arrives in the meantime starts right afterwards.

## Interface (version 1)

Base: `https://<address>:47867/api/v1`, JSON, `Authorization: Bearer <access key>`.

| Call | Purpose |
|---|---|
| `GET /hello` | detection (no key): `app` (`transkriptor`), `api`, `server_id` |
| `POST /pair` | `{code, device}` → `{token}` (no key) |
| `POST /unpair` | remove the pairing |
| `GET /state?since=<rev>&wait=<s>` | state; waits up to 25 s for a change |
| `GET /upload?id=&name=&size=` | will the recording be accepted, and how many bytes are already there? |
| `POST /upload?id=&name=&offset=&size=&start=0/1&language=&diarize=0/1` | recording (from `offset`) as raw data |
| `POST /action/<name>` | `start`, `restart_all`, `pause`, `resume`, `cancel_current`, `cancel_all`, `clear_finished` |
| `POST /items/<id>/remove`, `/retry` | remove an entry, transcribe it again |
| `POST /settings` | `rec_language`, `model`, `device`, `out_format`, `timestamps`, `diarize`, `num_speakers` |
| `GET /library` | finished transcripts with their files |
| `GET /files/<key>` | TXT or PDF, with `Range` |

Errors: HTTP status and `{"error": "<code>"}`, for example `not_paired`, `route_disabled`, `busy`, `empty`, `all_done`, `item_active`,
`unsupported_type`, `too_large`, `disk_full`, `app_busy`.

## Tests

* `python tools/remote_test.py` – server from the outside, with the real main window and a dummy instead of Whisper
* `python tools/remote_exe_test.py …` – installed Windows program with a real transcription
* `python tools/remote_demo.py <folder>` – counterpart for the tests of the Android app
