"""Netzwerkadressen des Rechners und Einordnung von Gegenstellen."""
from __future__ import annotations

import ipaddress
import socket
import sys

LOOPBACK = ipaddress.ip_network("127.0.0.0/8")
TAILSCALE_NET = ipaddress.ip_network("100.64.0.0/10")  # Tailscale vergibt Adressen aus diesem Bereich
LAN_NETS = [ipaddress.ip_network(n) for n in ("192.168.0.0/16", "10.0.0.0/8", "172.16.0.0/12", "169.254.0.0/16")]


def classify(addr: str) -> str:
    """'lan' | 'tailscale' | 'local' | 'other' für eine IPv4-Adresse."""
    try:
        ip = ipaddress.ip_address(addr)
    except ValueError:
        return "other"
    if ip.version != 4:
        return "other"
    if ip in LOOPBACK:
        return "local"
    if ip in TAILSCALE_NET:
        return "tailscale"
    if any(ip in n for n in LAN_NETS):
        return "lan"
    return "other"


def _primary_ipv4() -> str | None:
    """Adresse der Standardroute (es wird kein Paket gesendet)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))  # TEST-NET-1, nie erreichbar
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


def _windows_ipv4() -> list[tuple[str, int]]:
    """(Adresse, Präfixlänge) aller Schnittstellen über iphlpapi.GetIpAddrTable."""
    import ctypes
    import struct

    size = ctypes.c_ulong(0)
    fn = ctypes.windll.iphlpapi.GetIpAddrTable
    fn(None, ctypes.byref(size), 0)
    buf = ctypes.create_string_buffer(size.value + 24 * 8)
    size = ctypes.c_ulong(len(buf))
    if fn(buf, ctypes.byref(size), 0) != 0:
        return []
    n = struct.unpack_from("<I", buf.raw, 0)[0]
    out = []
    for i in range(n):
        addr, _index, mask = struct.unpack_from("<4sII", buf.raw, 4 + i * 24)
        out.append((socket.inet_ntoa(addr), bin(mask).count("1")))
    return out


def _interfaces() -> list[tuple[str, int]]:
    try:
        found = _windows_ipv4() if sys.platform == "win32" else _posix_ipv4()
    except Exception:  # noqa: BLE001
        found = []
    if not found:
        try:
            found = [(i[4][0], 24) for i in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)]
        except OSError:
            pass
    return found


def all_ipv4() -> list[str]:
    # Einzeladressen (/32) gehören zu VPN-Tunneln (z. B. NordVPN) und sind aus dem Heimnetz nicht erreichbar;
    # Ausnahme ist Tailscale, das ebenfalls /32 verwendet.
    out = [a for a, prefix in _interfaces() if prefix < 32 or classify(a) == "tailscale"]
    first = _primary_ipv4()
    order = {"192": 0, "172": 1, "10": 2}
    out.sort(key=lambda a: (a != first, order.get(a.split(".", 1)[0], 3)))
    seen: list[str] = []
    for a in out:
        if a not in seen and classify(a) in ("lan", "tailscale"):
            seen.append(a)
    # Automatische Notadressen (169.254.…) nur, wenn es nichts Besseres gibt
    good = [a for a in seen if not a.startswith("169.254.")]
    return good or seen


# Netze von Containern und virtuellen Maschinen: vom Handy aus nicht erreichbar
VIRTUAL_INTERFACES = ("docker", "br-", "veth", "virbr", "vnet", "lxc", "lxd", "podman", "cni", "flannel", "cali", "vmnet", "vboxnet")


def _posix_ipv4() -> list[tuple[str, int]]:
    """(Adresse, Präfixlänge) aller Schnittstellen über ``ip``; fehlt der Befehl, fragt _ioctl_ipv4 den Kernel."""
    import re
    import subprocess

    try:
        txt = subprocess.run(["ip", "-4", "-o", "addr"], capture_output=True, text=True, timeout=5).stdout
        found = re.findall(r"^\d+:\s+(\S+)\s+inet (\d+\.\d+\.\d+\.\d+)(?: peer \S+?)?/(\d+)", txt, re.M)
    except (OSError, subprocess.SubprocessError):
        found = _ioctl_ipv4()
    return [(a, int(p)) for name, a, p in found if not name.startswith(VIRTUAL_INTERFACES)]


def _ioctl_ipv4() -> list[tuple[str, str, int]]:
    import fcntl
    import struct

    out = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        for _index, name in socket.if_nameindex():
            request = struct.pack("256s", name.encode()[:15])
            try:
                addr = fcntl.ioctl(s.fileno(), 0x8915, request)[20:24]  # SIOCGIFADDR
                mask = fcntl.ioctl(s.fileno(), 0x891B, request)[20:24]  # SIOCGIFNETMASK
            except OSError:
                continue  # Schnittstelle ohne IPv4-Adresse
            out.append((name, socket.inet_ntoa(addr), int.from_bytes(mask, "big").bit_count()))
    return out


def addresses() -> dict[str, list[str]]:
    """{'lan': [...], 'tailscale': [...]} – die Adresse der Standardroute steht vorn."""
    res: dict[str, list[str]] = {"lan": [], "tailscale": []}
    for a in all_ipv4():
        res[classify(a)].append(a)
    return res


def host_name() -> str:
    try:
        return socket.gethostname() or "PC"
    except OSError:
        return "PC"
