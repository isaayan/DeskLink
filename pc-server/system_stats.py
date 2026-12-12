"""How busy this computer is, for the phone's panel.

Only numbers leave the computer: load, memory, disk, network speed, battery,
temperatures and the graphics card's name. No process names, paths or users.
"""

import os
import platform
import shutil
import subprocess
import threading
import time
from typing import Any, Dict, List, Optional

try:
    import psutil
except ImportError:  # The panel still shows what it can without it.
    psutil = None

# Several phones asking at once read the same numbers.
FRESH_SECONDS = 1.0
GPU_FRESH_SECONDS = 3.0
GPU_TIMEOUT_SECONDS = 2.0
NO_WINDOW = 0x08000000 if os.name == "nt" else 0


def os_name() -> str:
    system = platform.system().lower()
    if system.startswith("win"):
        return "windows"
    if system == "darwin":
        return "macos"
    return "linux"


def _round(value: float, digits: int = 1) -> float:
    return round(float(value), digits)


def parse_nvidia(output: str) -> List[Dict[str, Any]]:
    """Read `nvidia-smi --query-gpu=name,utilization.gpu,temperature.gpu,memory.used,memory.total`."""
    cards = []
    for line in output.splitlines()[:4]:
        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 5:
            continue
        name, load, temp, used, total = parts
        try:
            cards.append({
                "name": name[:60],
                "load": _round(load),
                "temp": _round(temp),
                "mem_used": int(float(used)) * 1024 * 1024,
                "mem_total": int(float(total)) * 1024 * 1024,
            })
        except ValueError:
            continue
    return cards


def pick_cpu_temp(readings: Dict[str, list]) -> Optional[float]:
    """The hottest processor sensor, from psutil.sensors_temperatures()."""
    preferred = ("coretemp", "k10temp", "zenpower", "cpu_thermal", "cpu-thermal", "acpitz")
    for name in preferred:
        values = [r.current for r in readings.get(name, []) if r.current and 0 < r.current < 130]
        if values:
            return _round(max(values))
    return None


class SystemStats:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._last: Optional[Dict[str, Any]] = None
        self._last_at = 0.0
        self._net: Optional[tuple] = None
        self._gpu: List[Dict[str, Any]] = []
        self._gpu_at = 0.0
        self._nvidia = shutil.which("nvidia-smi")
        if psutil:
            psutil.cpu_percent(interval=None)  # The first reading is always 0.

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            now = time.monotonic()
            if self._last is None or now - self._last_at >= FRESH_SECONDS:
                self._last = self._read(now)
                self._last_at = now
            return dict(self._last)

    def _read(self, now: float) -> Dict[str, Any]:
        data: Dict[str, Any] = {"type": "stats", "os": os_name(), "gpu": self._gpus(now)}
        if not psutil:
            return data
        data["cpu"] = _round(psutil.cpu_percent(interval=None))
        data["cores"] = psutil.cpu_count() or 0
        memory = psutil.virtual_memory()
        data["ram"] = {"used": memory.total - memory.available, "total": memory.total}
        try:
            disk = psutil.disk_usage(os.environ.get("SystemDrive", "C:") + "\\" if os.name == "nt" else "/")
            data["disk"] = {"used": disk.used, "total": disk.total}
        except OSError:
            pass
        data["net"] = self._network(now)
        data["uptime"] = int(time.time() - psutil.boot_time())
        battery = psutil.sensors_battery() if hasattr(psutil, "sensors_battery") else None
        if battery is not None:
            data["battery"] = {"percent": _round(battery.percent, 0), "plugged": bool(battery.power_plugged)}
        if hasattr(psutil, "sensors_temperatures"):
            try:
                data["cpu_temp"] = pick_cpu_temp(psutil.sensors_temperatures())
            except (OSError, AttributeError):
                pass
        return data

    def _network(self, now: float) -> Dict[str, float]:
        counters = psutil.net_io_counters()
        current = (now, counters.bytes_recv, counters.bytes_sent)
        previous, self._net = self._net, current
        if not previous or now - previous[0] <= 0:
            return {"down": 0, "up": 0}
        seconds = now - previous[0]
        return {
            "down": max(0, int((current[1] - previous[1]) / seconds)),
            "up": max(0, int((current[2] - previous[2]) / seconds)),
        }

    def _gpus(self, now: float) -> List[Dict[str, Any]]:
        if not self._nvidia or now - self._gpu_at < GPU_FRESH_SECONDS:
            return self._gpu
        self._gpu_at = now
        try:
            result = subprocess.run(
                [self._nvidia, "--query-gpu=name,utilization.gpu,temperature.gpu,memory.used,memory.total",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=GPU_TIMEOUT_SECONDS, creationflags=NO_WINDOW,
            )
            self._gpu = parse_nvidia(result.stdout) if result.returncode == 0 else []
        except (OSError, subprocess.SubprocessError):
            self._gpu = []
        return self._gpu
