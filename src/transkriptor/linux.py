"""Linux: Programmstart, Schriften, Startmenue-Eintrag und Aufraeumen beim Beenden.

Unter Windows wird dieses Modul nicht geladen.
"""

import ctypes
import os
import signal
import socket

from . import EDITION, __version__, paths

DESKTOP_ID = EDITION["linux_app_id"]
FONT_EXTS = (".ttf", ".otf")
# Zertifikatslisten der verbreiteten Distributionen (Debian/Arch, Fedora/RHEL, openSUSE)
CA_FILES = ("/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt",
            "/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem", "/etc/ssl/ca-bundle.pem",
            "/var/lib/ca-certificates/ca-bundle.pem")
# Dateitypen fuer „Oeffnen mit“ (passend zu engine.SUPPORTED_EXTS)
MIME_TYPES = (
    "audio/mpeg", "audio/aac", "audio/mp4", "audio/x-m4a", "audio/wav", "audio/x-wav", "audio/vnd.wave", "audio/flac",
    "audio/x-flac", "audio/ogg", "audio/opus", "audio/x-vorbis+ogg", "audio/x-opus+ogg", "audio/x-ms-wma", "audio/AMR",
    "audio/AMR-WB", "video/mp4", "video/x-m4v", "video/x-matroska", "video/webm", "video/quicktime", "video/x-msvideo",
    "video/vnd.avi", "video/mp2t", "video/3gpp",
)
# Qt braucht diese Bibliotheken fuer die Fenster; auf manchen Systemen fehlt eine davon (oft libxcb-cursor,
# unter openSUSE auch libgthread).
# Die Pakete enthalten Ersatz im Ordner lib. Reihenfolge: Abhaengigkeiten zuerst.
FALLBACK_LIBS = (
    "libgthread-2.0.so.0", "libX11-xcb.so.1", "libxcb-render.so.0", "libxcb-shm.so.0", "libxcb-shape.so.0", "libxcb-xfixes.so.0", "libxcb-randr.so.0",
    "libxcb-sync.so.1", "libxcb-xkb.so.1", "libxcb-util.so.1", "libxcb-image.so.0", "libxcb-render-util.so.0", "libxcb-keysyms.so.1",
    "libxcb-icccm.so.4", "libxcb-cursor.so.0", "libxkbcommon-x11.so.0", "libxkbcommon.so.0", "libwayland-client.so.0", "libwayland-cursor.so.0",
)
PR_SET_PDEATHSIG, PR_SET_NAME = 1, 15


def _prctl(option, value) -> None:
    try:
        ctypes.CDLL(None).prctl(option, value, 0, 0, 0)
    except (OSError, AttributeError):
        pass


def prepare() -> None:
    """Vor allem anderen: Prozessname, Bibliotheken und Zertifikate."""
    _prctl(PR_SET_NAME, b"transkriptor")
    preload_libraries(os.path.join(paths.install_root(), "lib"))
    # Das mitgelieferte Python kennt nur die Pfade von Debian
    if not os.environ.get("SSL_CERT_FILE") and not os.path.exists("/etc/ssl/cert.pem"):
        found = next((p for p in CA_FILES if os.path.isfile(p)), None)
        if found:
            os.environ["SSL_CERT_FILE"] = found


def preload_libraries(folder) -> list:
    """Laedt den mitgelieferten Ersatz fuer Bibliotheken, die im System fehlen. Gibt deren Namen zurueck."""
    used = []
    if not os.path.isdir(folder):
        return used
    for name in FALLBACK_LIBS:
        try:
            ctypes.CDLL(name)
            continue
        except OSError:
            pass
        if name == "libxkbcommon-x11.so.0":  # gehoert zu genau einer Version von libxkbcommon
            _load(folder, "libxkbcommon.so.0", used)
        _load(folder, name, used)
    return used


def _load(folder, name, used) -> None:
    try:
        ctypes.CDLL(os.path.join(folder, name), mode=ctypes.RTLD_GLOBAL)
        used.append(name)
    except OSError:
        pass  # Qt meldet beim Start, was fehlt


def die_with_parent() -> None:
    """Der Arbeitsprozess endet mit dem Programm, auch wenn dieses abstuerzt (und selbst waehrend einer Pause)."""
    parent = os.getppid()
    _prctl(PR_SET_PDEATHSIG, signal.SIGKILL)
    if os.getppid() != parent:  # das Programm ist genau in diesem Moment beendet worden
        os._exit(1)


# --------------------------------------------------------------------------- Schriften
def load_fonts() -> int:
    """Mitgelieferte Schriften anmelden, damit alle Oberflaechensprachen und PDF-Dateien ueberall lesbar sind."""
    from PySide6.QtGui import QFontDatabase
    folder, count = os.path.join(paths.install_root(), "fonts"), 0
    if os.path.isdir(folder):
        for name in sorted(os.listdir(folder)):
            if name.lower().endswith(FONT_EXTS) and QFontDatabase.addApplicationFont(os.path.join(folder, name)) >= 0:
                count += 1
    return count


# --------------------------------------------------------------------------- Beenden durch das System
_signal_parts = []


def on_terminate(callback) -> None:
    """Abmelden, Herunterfahren, Strg+C: callback laeuft im GUI-Thread statt eines sofortigen Abbruchs."""
    from PySide6.QtCore import QSocketNotifier
    read, write = socket.socketpair()
    read.setblocking(False)
    write.setblocking(False)
    signal.set_wakeup_fd(write.fileno())
    for number in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(number, lambda *_: None)
    notifier = QSocketNotifier(read.fileno(), QSocketNotifier.Type.Read)

    def fired(*_):
        try:
            read.recv(64)
        except OSError:
            return
        callback()

    notifier.activated.connect(fired)
    _signal_parts[:] = [read, write, notifier]


# --------------------------------------------------------------------------- Startmenue und Autostart
def exec_line(*args) -> str:
    """Befehlszeile fuer .desktop-Dateien (Anfuehrungszeichen und Sonderzeichen nach der Freedesktop-Vorgabe)."""
    def quote(text):
        for char in '\\"`$':
            text = text.replace(char, "\\" + char)
        # \ gilt in .desktop-Dateien selbst als Sonderzeichen, % leitet Feldcodes ein
        return '"' + text.replace("\\", "\\\\").replace("%", "%%") + '"'
    return " ".join([*(quote(a) for a in paths.program_command()), *args])


def desktop_entry(*args, menu=True, command="") -> str:
    """Inhalt der .desktop-Datei; command ersetzt den Programmpfad (fuer die Pakete, siehe installer/build_linux.sh)."""
    lines = ["[Desktop Entry]", "Type=Application", f"Name={EDITION['name']}",
             "Comment=Turn audio and video into text, locally on this computer",
             "Comment[de]=Audio und Video in Text umwandeln, lokal auf diesem Computer",
             "Comment[fr]=Convertir l’audio et la vidéo en texte, en local sur cet ordinateur",
             f"Exec={' '.join([command, *args]) if command else exec_line(*args)}", f"Icon={DESKTOP_ID}", "Terminal=false",
             "StartupNotify=true", f"StartupWMClass={DESKTOP_ID}"]
    if menu:
        lines += ["Categories=AudioVideo;Audio;Utility;", "Keywords=whisper;transcription;speech;subtitles;",
                  f"MimeType={';'.join(MIME_TYPES)};", f"X-AppImage-Version={__version__}"]
    else:
        # TryExec: ist das Programm entfernt, uebergeht die Arbeitsumgebung den Eintrag
        lines += [f"TryExec={paths.program_command()[0]}", "X-GNOME-Autostart-enabled=true"]
    return "\n".join(lines) + "\n"


def _data_home() -> str:
    return os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")


def _menu_files() -> tuple:
    return (os.path.join(_data_home(), "applications", DESKTOP_ID + ".desktop"),
            os.path.join(_data_home(), "icons", "hicolor", "512x512", "apps", DESKTOP_ID + ".png"))


def write_file(path: str, data: bytes) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".part", "wb") as fh:
        fh.write(data)
    os.replace(path + ".part", path)


def add_menu_entry() -> str:
    """Startmenue-Eintrag fuer das AppImage; das .deb-Paket bringt seinen eigenen mit."""
    entry, icon = _menu_files()
    with open(os.path.join(paths.assets_dir(), "icon-512.png"), "rb") as fh:
        write_file(icon, fh.read())
    write_file(entry, desktop_entry("%F").encode("utf-8"))
    return entry


def remove_menu_entry() -> None:
    for path in _menu_files():
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


def refresh_entries() -> None:
    """AppImage verschoben oder durch eine neue Version ersetzt: vorhandene Eintraege auf die neue Datei umstellen."""
    if not paths.appimage():
        return
    from .remote import linuxconf
    try:
        if linuxconf.autostart_enabled():
            linuxconf.set_autostart(True)
        if os.path.exists(_menu_files()[0]):
            add_menu_entry()
    except OSError:
        pass


def command_line(args) -> int | None:
    """Befehle ohne Fenster. None = das Programm normal starten."""
    if args == ["--version"]:
        print(f"{EDITION['name']} {__version__}")
    elif args == ["--add-to-menu"]:
        print(add_menu_entry())
    elif args == ["--remove-from-menu"]:
        remove_menu_entry()
    elif args and args[0] in ("--help", "-h"):
        print(f"{EDITION['name']} {__version__}\n\n"
              "transkriptor [FILE …]           open the window and add files or folders\n"
              "transkriptor --tray             start in the notification area\n"
              "transkriptor --add-to-menu      add the AppImage to the application menu\n"
              "transkriptor --remove-from-menu remove it from the application menu\n"
              "transkriptor --version          show the version")
    else:
        return None
    return 0
