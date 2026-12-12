"""Lock, sleep, restart or shut down this computer, and wake other computers.

Waking uses Wake-on-LAN: a "magic packet" that the network card listens for
while the computer is off. check_wake_readiness() reports which conditions on
this computer are met, so the user can decide which wake method fits them.
"""

import ipaddress
import json
import re
import socket
import subprocess
import sys
from typing import Dict, List, Optional

ACTIONS = ("lock", "sleep", "hibernate", "restart", "shutdown", "cancel")
DELAY_SECONDS = 15
_NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0


class PowerError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def _run(args: List[str], timeout: float = 10) -> subprocess.CompletedProcess:
    return subprocess.run(
        args, capture_output=True, text=True, timeout=timeout,
        creationflags=_NO_WINDOW,
    )


def _windows(action: str) -> List[List[str]]:
    rundll = ["rundll32.exe"]
    return {
        "lock": [rundll + ["user32.dll,LockWorkStation"]],
        # SetSuspendState(hibernate, force, disableWakeEvents)
        "sleep": [rundll + ["powrprof.dll,SetSuspendState", "0,1,0"]],
        "hibernate": [["shutdown", "/h"]],
        "restart": [["shutdown", "/r", "/t", str(DELAY_SECONDS)]],
        "shutdown": [["shutdown", "/s", "/t", str(DELAY_SECONDS)]],
        "cancel": [["shutdown", "/a"]],
    }[action]


def _macos(action: str) -> List[List[str]]:
    script = 'tell application "System Events" to {}'
    return {
        "lock": [["pmset", "displaysleepnow"]],
        "sleep": [["pmset", "sleepnow"]],
        "hibernate": [["pmset", "sleepnow"]],
        "restart": [["osascript", "-e", script.format("restart")]],
        "shutdown": [["osascript", "-e", script.format("shut down")]],
        "cancel": [],
    }[action]


def _linux(action: str) -> List[List[str]]:
    minutes = "+1"
    return {
        "lock": [["loginctl", "lock-session"], ["xdg-screensaver", "lock"]],
        "sleep": [["systemctl", "suspend"]],
        "hibernate": [["systemctl", "hibernate"]],
        "restart": [["shutdown", "-r", minutes]],
        "shutdown": [["shutdown", "-h", minutes]],
        "cancel": [["shutdown", "-c"]],
    }[action]


def commands_for(action: str, platform: str = sys.platform) -> List[List[str]]:
    """Commands to try in order; the first that succeeds wins."""
    if action not in ACTIONS:
        raise PowerError("bad_action")
    if platform == "win32":
        return _windows(action)
    if platform == "darwin":
        return _macos(action)
    return _linux(action)


def run_action(action: str) -> None:
    commands = commands_for(action)
    if not commands:
        raise PowerError("unsupported")
    for args in commands:
        try:
            result = _run(args)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if result.returncode == 0:
            return
    raise PowerError("failed")


# ----- Wake-on-LAN -----
def normalize_mac(mac: object) -> str:
    digits = re.sub(r"[^0-9a-fA-F]", "", str(mac or ""))
    if len(digits) != 12 or digits in ("0" * 12, "f" * 12, "F" * 12):
        raise PowerError("bad_mac")
    return ":".join(digits[i:i + 2] for i in range(0, 12, 2)).upper()


def magic_packet(mac: str) -> bytes:
    return b"\xff" * 6 + bytes.fromhex(normalize_mac(mac).replace(":", "")) * 16


def wake_targets(requested: object, own_broadcast: object) -> List[str]:
    """Where a helper may send a wake signal: only to its own home network.

    A phone asks with the sleeping computer's broadcast address. It is used only
    when it is a private (home network) address, never a public or loopback one.
    """
    targets = []
    for raw in (own_broadcast, requested):
        try:
            address = ipaddress.IPv4Address(str(raw or "").strip())
        except ValueError:
            continue
        usable = address.is_private and not (address.is_loopback or address.is_link_local or address.is_unspecified)
        if usable and str(address) not in targets:
            targets.append(str(address))
    return targets


def send_magic_packet(mac: str, targets: Optional[List[str]] = None) -> int:
    """Broadcast a wake packet. Returns how many addresses it was sent to."""
    packet = magic_packet(mac)
    addresses = []
    for target in (targets or []) + ["255.255.255.255"]:
        try:
            address = str(ipaddress.IPv4Address(str(target)))
        except ValueError:
            continue
        if address not in addresses:
            addresses.append(address)
    sent = 0
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        for address in addresses:
            for target_port in (9, 7):  # The two ports wake-on-LAN cards listen on.
                try:
                    sock.sendto(packet, (address, target_port))
                    sent += 1
                except OSError:
                    pass
    if not sent:
        raise PowerError("send_failed")
    return sent


def broadcast_for(ip: str, prefix: int) -> str:
    network = ipaddress.IPv4Network(f"{ip}/{prefix}", strict=False)
    return str(network.broadcast_address)


# ----- Readiness check -----
_PS_SCRIPT = r"""
$ErrorActionPreference = 'SilentlyContinue'
$ip = '__IP__'
$addr = Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -eq $ip } | Select-Object -First 1
$out = @{}
if ($addr) {
  $nic = Get-NetAdapter -InterfaceIndex $addr.InterfaceIndex
  $pm = Get-NetAdapterPowerManagement -Name $nic.Name
  $out.name = $nic.Name
  $out.description = $nic.InterfaceDescription
  $out.mac = $nic.MacAddress
  $out.media = [string]$nic.PhysicalMediaType
  $out.prefix = $addr.PrefixLength
  $out.magic = [string]$pm.WakeOnMagicPacket
  $out.arp_offload = [string]$pm.ArpOffload
  $out.device_sleep = [string]$pm.DeviceSleepOnDisconnect
}
$out.hiberboot = (Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Power').HiberbootEnabled
$out.hibernate = (Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Power').HibernateEnabled
$out | ConvertTo-Json -Compress
"""


def _windows_facts(ip: str) -> Dict[str, object]:
    script = _PS_SCRIPT.replace("__IP__", str(ipaddress.IPv4Address(ip)))
    result = _run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], timeout=25)
    try:
        data = json.loads(result.stdout.strip() or "{}")
    except ValueError:
        data = {}
    return data if isinstance(data, dict) else {}


def _unix_facts(ip: str) -> Dict[str, object]:
    facts: Dict[str, object] = {}
    try:
        output = _run(["ifconfig"] if sys.platform == "darwin" else ["ip", "-o", "addr"]).stdout
    except (OSError, subprocess.TimeoutExpired):
        return facts
    if sys.platform == "darwin":
        for block in re.split(r"\n(?=\S)", output):
            if f"inet {ip} " in block:
                facts["name"] = block.split(":")[0]
                mac = re.search(r"ether ([0-9a-f:]{17})", block)
                mask = re.search(r"netmask 0x([0-9a-f]{8})", block)
                if mac:
                    facts["mac"] = mac.group(1)
                if mask:
                    facts["prefix"] = bin(int(mask.group(1), 16)).count("1")
        try:
            pm = _run(["pmset", "-g"]).stdout
            womp = re.search(r"womp\s+(\d)", pm)
            if womp:
                facts["magic"] = "Enabled" if womp.group(1) == "1" else "Disabled"
        except (OSError, subprocess.TimeoutExpired):
            pass
        return facts
    for line in output.splitlines():
        match = re.search(r"^\d+:\s+(\S+)\s+inet\s+([\d.]+)/(\d+)", line)
        if match and match.group(2) == ip:
            facts["name"] = match.group(1)
            facts["prefix"] = int(match.group(3))
            try:
                with open(f"/sys/class/net/{facts['name']}/address") as handle:
                    facts["mac"] = handle.read().strip()
            except OSError:
                pass
            wireless = f"/sys/class/net/{facts['name']}/wireless"
            facts["media"] = "Native 802.11" if _exists(wireless) else "802.3"
    return facts


def _exists(path: str) -> bool:
    try:
        open(path).close()
        return True
    except IsADirectoryError:
        return True
    except OSError:
        return False


def check_wake_readiness(ip: str) -> Dict[str, object]:
    """What this computer needs before it can be woken remotely.

    Each check is "ok", "bad" or "unknown" (could not be read without admin).
    """
    try:
        facts = _windows_facts(ip) if sys.platform == "win32" else _unix_facts(ip)
    except (OSError, subprocess.TimeoutExpired, ValueError):
        facts = {}
    media = str(facts.get("media", "")).lower()
    wired = "unknown" if not media else ("bad" if "802.11" in media or "wireless" in media else "ok")
    magic = str(facts.get("magic", "")).lower()
    checks = {
        "wired": wired,
        "magic_packet": "ok" if magic == "enabled" else ("bad" if magic == "disabled" else "unknown"),
        "fast_startup": "unknown",
        "bios": "unknown",
    }
    if sys.platform == "win32":
        hiberboot = facts.get("hiberboot")
        if hiberboot is not None:
            checks["fast_startup"] = "bad" if int(hiberboot) == 1 else "ok"
    else:
        checks["fast_startup"] = "ok"
    mac = ""
    try:
        mac = normalize_mac(facts.get("mac"))
    except PowerError:
        pass
    broadcast = ""
    try:
        broadcast = broadcast_for(ip, int(facts.get("prefix") or 24))
    except (ValueError, TypeError):
        pass
    return {
        "mac": mac,
        "ip": ip,
        "broadcast": broadcast,
        "adapter": str(facts.get("description") or facts.get("name") or ""),
        "hibernate": bool(facts.get("hibernate", 1)) if sys.platform == "win32" else True,
        "checks": checks,
        "platform": sys.platform,
    }
