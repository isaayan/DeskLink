"""
DeskLink - Local Wi-Fi Remote Desktop Server
Unlimited, zero-timeout, ultra-low-latency screen streaming & input server
for Android app and mobile web clients over local Wi-Fi.
"""

import asyncio
import hashlib
import hmac
import io
import json
import logging
import math
import os
import socket
import sys
import threading
import time
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Awaitable, Callable, Dict, Optional, Set, Tuple

# Import input_controller before mss so the Windows backend can initialize DPI
# awareness before mss queries monitor geometry.
import clipboard
import features
import files
import input_controller as ic
import mss
import remote
import security
import securelink
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageChops, ImageDraw, ImageGrab

BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
MOBILE_WEB_DIR = (
    BASE_DIR / "mobile-web"
    if getattr(sys, "frozen", False)
    else BASE_DIR.parent / "mobile-web"
)


VERSION = "3.5.1"
logger = logging.getLogger("desklink")

# mss 11 removes the lowercase alias; older versions only have that one.
_new_screen_capture = getattr(mss, "MSS", None) or mss.mss

# WebSocket close codes understood by the phone client
CLOSE_BAD_PIN = 4001
CLOSE_KICKED = 4002
CLOSE_LOCKED = 4029
CLOSE_OUTDATED = 4426  # An old page that still sends the PIN in plain text


def get_local_ip() -> str:
    """Detect the machine's primary local Wi-Fi/LAN IPv4 address."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"


# One thread, so commands from several phones cannot interleave.
_input_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="desklink-input")


# A phone says something at least every two seconds. If it holds a mouse button and
# falls silent for this long, it is gone and the button is let go.
SILENT_SECONDS = 6.0


class ClientSession:
    """One connected phone."""

    def __init__(self, loop: asyncio.AbstractEventLoop):
        self.loop = loop
        self.closed = asyncio.Event()
        self.close_code: Optional[int] = None
        self.held_buttons: Set[str] = set()
        self.send_text: Optional[Callable[[str], Awaitable[None]]] = None
        self.info: Dict[str, str] = {"kind": "local", "name": "", "device": ""}
        self.transfers = features.SessionFiles()
        self.tasks: Set[asyncio.Task] = set()
        # The phone may ask for no picture, e.g. when it is used only as a panel.
        self.video_off = False
        self.last_heard = time.monotonic()

    def run_input(self, msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Run one command and remember which buttons it leaves pressed. Input thread only."""
        kind = msg.get("type")
        if kind == "mouse_down":
            self.held_buttons.add(_message_button(msg))
        reply = handle_input_command(msg)
        if kind == "mouse_up":
            # Only now: if letting go failed, the button still counts as pressed.
            self.held_buttons.discard(_message_button(msg))
        return reply

    def release_buttons(self) -> None:
        """A phone that vanishes mid-drag must not leave a button pressed."""
        while self.held_buttons:
            try:
                ic.mouse_button(self.held_buttons.pop(), "up")
            except Exception:
                logger.exception("Could not release mouse button")

    def release_if_silent(self) -> None:
        if self.held_buttons and time.monotonic() - self.last_heard > SILENT_SECONDS:
            _input_executor.submit(self.release_buttons)

    def kick(self, code: int) -> None:
        """Disconnect this phone. Safe to call from any thread."""

        def close() -> None:
            self.close_code = code
            self.closed.set()

        self._on_loop(close)

    def post(self, message: Dict[str, Any]) -> None:
        """Send a message to this phone. Safe to call from any thread."""

        async def send() -> None:
            try:
                if self.send_text:
                    await self.send_text(json.dumps(message))
            except (WebSocketDisconnect, RuntimeError):
                pass

        self._on_loop(lambda: self.loop.create_task(send()))

    def _on_loop(self, callback: Callable[[], Any]) -> None:
        try:
            self.loop.call_soon_threadsafe(callback)
        except RuntimeError:
            pass  # The server loop has already stopped.


class ServerState:
    def __init__(self, pin: str, port: int = 8765):
        self.pin: str = pin
        self.port: int = port
        self.active_monitor: int = 1  # 1 = primary monitor in mss
        self.quality: int = 55        # JPEG quality 25..95
        self.fps: int = 30            # Target FPS 5..45
        self.max_width: int = 1024    # Max frame width for ultra-low-latency Wi-Fi streaming
        self.detail: int = 0          # Pixels the phone can show across; a still screen is sent this sharp
        self.draw_server_cursor: bool = True  # Draw cursor directly into JPEG frames
        self.clients: Set[ClientSession] = set()
        self.view_only: bool = False  # Phones can watch but not control
        self.on_status_change: Optional[Callable[[], None]] = None
        # "connected", "disconnected" or "file", plus details; called from the server thread.
        self.on_event: Optional[Callable[[str, Dict[str, str]], None]] = None
        self.on_show_window: Optional[Callable[[], None]] = None
        self.files = files.FileService()
        self.features = features.Features(self.files, lambda: self.view_only)
        self.features.on_file_received = lambda path: self.emit("file", {"path": path})
        self.remote_settings = remote.RemoteSettings()
        self.save_settings: Callable[[], None] = lambda: None
        self.approve_device: Optional[remote.Approver] = None
        self.agent: Optional[remote.RemoteAgent] = None
        self._monitors_cache = self._read_monitors()

    def _read_monitors(self):
        with _new_screen_capture() as sct:
            return [dict(m) for m in sct.monitors]

    def get_monitors(self):
        try:
            self._monitors_cache = self._read_monitors()
        except Exception:
            pass
        return self._monitors_cache

    def current_monitor_rect(self) -> dict:
        mons = self._monitors_cache
        idx = self.active_monitor
        if 0 <= idx < len(mons):
            return mons[idx]
        return mons[1] if len(mons) > 1 else mons[0]

    def disconnect_all(self, code: int = CLOSE_KICKED) -> None:
        for session in list(self.clients):
            session.kick(code)

    def set_view_only(self, enabled: bool) -> None:
        self.view_only = enabled
        for session in list(self.clients):
            if self.watching(session):
                _input_executor.submit(session.release_buttons)
            session.post({"type": "meta", "view_only": self.watching(session)})

    def watching(self, session: "ClientSession") -> bool:
        """May this phone only watch: no mouse, keys, clipboard or power?"""
        if self.view_only:
            return True
        device = self.remote_settings.devices.get(session.info.get("device", ""), {})
        return device.get("access") == "view"

    def device_connected(self, device_id: str) -> bool:
        return any(s.info.get("device") == device_id for s in self.clients)

    def set_unattended(self, device_id: str, level: str) -> bool:
        """Let a paired phone connect without anyone saying yes here.

        Only while that phone is connected right now: someone has the phone in hand
        and is at this computer, so a stolen link or a guess cannot switch this on.
        Turning it off works any time.
        """
        device = self.remote_settings.devices.get(device_id)
        if device is None or level not in remote.UNATTENDED:
            return False
        if level != "off" and not self.device_connected(device_id):
            return False
        device["unattended"] = level
        if level == "off" and self.agent:
            self.agent.forget_approval(device_id)
        return True

    def set_access(self, device_id: str, access: str) -> bool:
        """Limit a paired phone to files, or give it the screen back."""
        device = self.remote_settings.devices.get(device_id)
        if device is None or access not in remote.ACCESS:
            return False
        device["access"] = access
        if access == "files" and device.get("unattended") == "all":
            device["unattended"] = "files"
        for session in list(self.clients):
            if session.info.get("device") != device_id or session.info.get("mode") == "files":
                continue
            if access == "files":
                session.kick(remote.CLOSE_FILES_ONLY)
            else:
                # Watching takes effect at once; giving control back too.
                if access == "view":
                    _input_executor.submit(session.release_buttons)
                session.post({"type": "meta", "view_only": self.watching(session)})
        return True

    def disconnect_device(self, device_id: str) -> None:
        if self.agent:
            self.agent.forget_approval(device_id)
        for session in list(self.clients):
            if session.info.get("device") == device_id:
                session.kick(remote.CLOSE_REVOKED)

    def offer_file(self, path: str) -> Dict[str, Any]:
        """Make a file available to every connected phone. Any thread."""
        offer = self.files.offer(Path(path))
        for session in list(self.clients):
            session.post({"type": "fs_offer", "file": offer})
        return offer

    def emit(self, event: str, details: Dict[str, str]) -> None:
        if self.on_event:
            try:
                self.on_event(event, details)
            except Exception:
                logger.exception("Event handler failed")

    def notify(self):
        if self.on_status_change:
            try:
                self.on_status_change()
            except Exception:
                pass


state = ServerState(
    pin=os.environ.get("DESKLINK_PIN") or security.generate_pin(),
    port=int(os.environ.get("DESKLINK_PORT", "8765")),
)

app = FastAPI(title="DeskLink Server", version=VERSION)

pin_guard = security.PinGuard()


_capture_tls = threading.local()
# Grabbing and encoding run on separate threads so that they can overlap.
_grab_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="desklink-grab")
_encode_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="desklink-encode")


@dataclass(frozen=True)
class Grab:
    """Raw screen pixels plus everything that affects the encoded picture."""

    size: Tuple[int, int]
    mode: str  # Pillow raw mode of the pixels
    pixels: bytes
    monitor: Tuple[int, int, int, int]  # left, top, width, height
    cursor: Optional[Tuple[int, int]]
    quality: int
    max_width: int


_MONITOR_CHECK_SECONDS = 3.0


def _get_sct():
    """Reuse one capture handle, replacing it when the display layout changes."""
    sct = getattr(_capture_tls, "sct", None)
    now = time.monotonic()
    if sct is not None and now - _capture_tls.checked_at >= _MONITOR_CHECK_SECONDS:
        _capture_tls.checked_at = now
        if state.get_monitors() != [dict(m) for m in sct.monitors]:
            sct.close()
            sct = None
    if sct is None:
        sct = _new_screen_capture()
        _capture_tls.sct = sct
        _capture_tls.checked_at = now
    return sct


def get_normalized_cursor(
    mon: Optional[dict] = None,
    pos: Optional[Tuple[int, int]] = None,
) -> Optional[Tuple[float, float]]:
    """Return normalized (nx, ny) in [0..1, 0..1] for the active monitor."""
    target_mon = mon if mon is not None else state.current_monitor_rect()
    return ic.get_normalized_cursor(target_mon, pos=pos)


def _make_cursor_msg(
    mon: Optional[dict] = None,
    pos: Optional[Tuple[int, int]] = None,
) -> Optional[Dict[str, Any]]:
    norm = get_normalized_cursor(mon, pos=pos)
    if norm is None:
        return None
    nx, ny = norm
    return {
        "type": "cursor",
        "x": round(nx, 4),
        "y": round(ny, 4),
    }


def _draw_cursor(img: Image.Image, grab: Grab) -> None:
    """Draw a crisp, high-contrast pointer at the real cursor position."""
    if grab.cursor is None:
        return
    cx, cy = grab.cursor
    left, top, width, height = grab.monitor
    if not (left <= cx < left + width and top <= cy < top + height):
        return

    scale_x = img.width / float(width)
    scale_y = img.height / float(height)
    x = int(round((cx - left) * scale_x))
    y = int(round((cy - top) * scale_y))

    # Scale arrow size gently so it stays crisp and easy to spot on phone screens
    s = max(1.0, img.width / 1024.0)
    base_arrow = [
        (0, 0),
        (0, 26),
        (6, 20),
        (11, 30),
        (15, 28),
        (10, 18),
        (19, 18),
    ]
    arrow = [(x + int(round(px * s)), y + int(round(py * s))) for px, py in base_arrow]
    closed = arrow + [arrow[0]]

    draw = ImageDraw.Draw(img)
    # 1. Subtle cyan outer highlight so cursor pops on both dark and light backgrounds
    draw.line(closed, fill=(34, 211, 238), width=max(5, int(round(6 * s))), joint="curve")
    # 2. Thick high-contrast black outline
    draw.line(closed, fill=(15, 23, 42), width=max(3, int(round(4 * s))), joint="curve")
    # 3. Crisp bright white inner arrow fill (leaving black + cyan borders intact outside)
    draw.polygon(arrow, fill=(255, 255, 255))


def grab_screen() -> Optional[Grab]:
    """Capture the active monitor with the persistent handle."""
    mon = state.current_monitor_rect()
    try:
        sct = _get_sct()
        monitors = sct.monitors
        state._monitors_cache = [dict(m) for m in monitors]
        idx = state.active_monitor
        if idx < 0 or idx >= len(monitors):
            idx = 1 if len(monitors) > 1 else 0
            state.active_monitor = idx
        mon = monitors[idx]
        raw = sct.grab(mon)
        size, mode, pixels = tuple(raw.size), "BGRX", raw.bgra
    except Exception:
        # Reset persistent handle in case display mode changed
        try:
            old = getattr(_capture_tls, "sct", None)
            if old:
                old.close()
        except Exception:
            pass
        _capture_tls.sct = None
        try:
            img = ImageGrab.grab(all_screens=(state.active_monitor == 0)).convert("RGB")
        except Exception:
            return None
        size, mode, pixels = img.size, "RGB", img.tobytes()

    return Grab(
        size=size,
        mode=mode,
        pixels=pixels,
        monitor=(mon["left"], mon["top"], max(mon["width"], 1), max(mon["height"], 1)),
        cursor=ic.get_cursor_pos_opt() if state.draw_server_cursor else None,
        quality=state.quality,
        max_width=state.max_width,
    )


_last_encoded: Optional[Tuple[Grab, bytes]] = None


def encode_jpeg(grab: Grab) -> bytes:
    """Resize, draw the cursor, and encode a fast 4:2:0 JPEG.

    Returns the same object while nothing changed, so callers can skip sending.
    """
    global _last_encoded
    if _last_encoded and _last_encoded[0] == grab:
        return _last_encoded[1]

    img = Image.frombytes("RGB", grab.size, grab.pixels, "raw", grab.mode)
    if img.width > grab.max_width:
        new_height = max(1, int(img.height * grab.max_width / img.width))
        img = img.resize((grab.max_width, new_height), Image.Resampling.BILINEAR)
    _draw_cursor(img, grab)

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=grab.quality, subsampling=2, optimize=False)
    _last_encoded = (grab, buf.getvalue())
    return _last_encoded[1]


SHARP_MAX_WIDTH = 3840
SHARP_QUALITY = 85
SHARP_AFTER = 0.25   # Seconds of calm before the sharp picture
SHARP_REFRESH = 0.5  # While only small things move (a clock, a spinner), refresh this often
SMALL_CHANGE = 0.004  # Share of the screen that may change and still count as calm


def sharp_width(grab: Grab, detail: int) -> int:
    """How wide the sharp picture is: what the phone can show, never more than the screen."""
    return max(grab.max_width, min(grab.size[0], detail, SHARP_MAX_WIDTH))


def changed_little(old: Grab, new: Grab) -> bool:
    """Did only a small part of the screen change, like a clock or a spinner?"""
    if old.size != new.size or old.mode != new.mode:
        return False
    step = len(old.mode) * 31  # Every 31st pixel, green channel
    a, b = old.pixels[1::step], new.pixels[1::step]
    count = min(len(a), len(b))
    if not count:
        return False
    diff = ImageChops.difference(
        Image.frombytes("L", (count, 1), a[:count]), Image.frombytes("L", (count, 1), b[:count])
    )
    changed = diff.point(lambda v: 255 if v > 16 else 0).histogram()[255]
    return changed / count <= SMALL_CHANGE


class FramePlan:
    """Choose, frame by frame, between a fast picture, a sharp one, or nothing.

    While things move, fast pictures keep it smooth. Once the screen is calm, one sharp
    picture follows. Small changes then refresh it now and then instead of blurring it.
    """

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self.clock = clock
        self.shown: Optional[Grab] = None
        self.changed_at = clock()
        self.input_at = float("-inf")
        self.sharp_sent = True
        self.sharp_at = float("-inf")

    def touched(self) -> None:
        """The phone sent input: keep it smooth for a moment."""
        self.input_at = self.clock()

    def redo_sharp(self) -> None:
        self.sharp_sent = False

    def decide(self, grab: Grab, small: Callable[[Grab, Grab], bool] = changed_little) -> str:
        now = self.clock()
        calm = now - self.changed_at >= SHARP_AFTER
        if self.shown is not None and grab == self.shown:
            return self._sharp(now) if calm and not self.sharp_sent else "skip"
        little = (
            self.shown is not None
            and now - self.input_at >= SHARP_AFTER
            and (grab.cursor, grab.quality, grab.max_width)
            == (self.shown.cursor, self.shown.quality, self.shown.max_width)
            and small(self.shown, grab)
        )
        if little and calm:
            if self.sharp_sent and now - self.sharp_at < SHARP_REFRESH:
                return "skip"
            self.shown = grab
            return self._sharp(now)
        self.shown = grab
        self.sharp_sent = False
        if not little:
            self.changed_at = now
        return "fast"

    def _sharp(self, now: float) -> str:
        self.sharp_sent = True
        self.sharp_at = now
        return "sharp"


def encode_sharp(grab: Grab, width: int) -> bytes:
    """A high-quality picture with full colour detail, for a screen that holds still."""
    img = Image.frombytes("RGB", grab.size, grab.pixels, "raw", grab.mode)
    if img.width > width:
        new_height = max(1, int(img.height * width / img.width))
        img = img.resize((width, new_height), Image.Resampling.LANCZOS)
    _draw_cursor(img, grab)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=SHARP_QUALITY, subsampling=0, optimize=False)
    return buf.getvalue()


def _input_error(exc: Exception) -> Dict[str, Any]:
    denied = isinstance(exc, PermissionError)
    return {
        "type": "error",
        "code": "input_permission_required" if denied else "input_unavailable",
    }


SECURITY_HEADERS = {
    # Only DeskLink's own files run on the page; it cannot be put inside another site.
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data: blob:; connect-src 'self' ws: wss: https:; worker-src 'self' blob:; "
        "object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
    ),
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    for name, value in SECURITY_HEADERS.items():
        response.headers.setdefault(name, value)
    return response


def _from_this_computer(request: Request) -> bool:
    # The address and the name asked for must both be this computer, so a website
    # that points its own name at 127.0.0.1 (DNS rebinding) gets nothing.
    host = (request.headers.get("host") or "").rsplit(":", 1)[0].strip("[]").lower()
    return (
        bool(request.client)
        and request.client.host in ("127.0.0.1", "::1")
        and host in ("127.0.0.1", "localhost", "::1")
    )


@app.post("/api/local/show")
async def api_local_show(request: Request):
    """A second DeskLink started on this computer asks the running one to show its window.
    Browsers always send an Origin header with a POST, so web pages cannot do this."""
    if not _from_this_computer(request) or request.headers.get("origin"):
        return JSONResponse(status_code=404, content={"detail": "Not Found"})
    callback = getattr(state, "on_show_window", None)
    if callback:
        callback()
    return Response(status_code=204)


@app.get("/api/info")
async def api_info(request: Request):
    # Only DeskLink itself asks this; other devices learn nothing before the PIN.
    if not _from_this_computer(request):
        return JSONResponse(status_code=404, content={"detail": "Not Found"})
    mons = state.get_monitors()
    # mss monitors[0] is "all monitors combined", 1..N are individual displays
    display_list = [
        {
            "index": i,
            "label": "Tüm Ekranlar" if i == 0 else f"Ekran {i}",
            "width": m["width"],
            "height": m["height"],
        }
        for i, m in enumerate(mons)
    ]
    return {
        "name": socket.gethostname(),
        "version": VERSION,
        "requires_pin": bool(state.pin),
        "monitors": display_list,
        "active_monitor": state.active_monitor,
        "quality": state.quality,
        "fps": state.fps,
        "max_width": state.max_width,
        "draw_server_cursor": state.draw_server_cursor,
        "clients": len(state.clients),
    }


@app.get("/api/health")
async def api_health(request: Request):
    if not _from_this_computer(request):
        return JSONResponse(status_code=404, content={"detail": "Not Found"})
    return {"ok": True, "name": socket.gethostname(), "clients": len(state.clients)}


def _numbers(msg: Dict[str, Any], *fields: Tuple[str, float]) -> Optional[Tuple[float, ...]]:
    """Read finite numbers from a client message, or None if any is invalid."""
    values = []
    for name, default in fields:
        try:
            value = float(msg.get(name, default))
        except (TypeError, ValueError, OverflowError):
            return None
        if not math.isfinite(value):
            return None
        values.append(value)
    return tuple(values)


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _move_to_message_point(msg: Dict[str, Any], mon: dict) -> bool:
    """Move to the message's x/y. False means the coordinates were invalid."""
    point = _numbers(msg, ("x", 0.5), ("y", 0.5))
    if point is None:
        return False
    ic.move_abs(_clamp(point[0], 0.0, 1.0), _clamp(point[1], 0.0, 1.0), mon)
    return True


def _message_button(msg: Dict[str, Any]) -> str:
    button = str(msg.get("button", "left")).lower()
    return button if button in {"left", "right", "middle"} else "left"


_last_click: Dict[str, Any] = {"button": "", "time": 0.0, "x": None, "y": None}


def _second_click(button: str, msg: Dict[str, Any]) -> bool:
    """True when this click follows another at the same spot quickly enough to make a double click.
    Windows counts that itself; macOS needs to be told it is the second click."""
    now = time.monotonic()
    point = _numbers(msg, ("x", -1), ("y", -1)) if "x" in msg and "y" in msg else None
    last = _last_click
    near = point is None or last["x"] is None or (
        abs(point[0] - last["x"]) < 0.02 and abs(point[1] - last["y"]) < 0.02)
    second = last["button"] == button and now - last["time"] < 0.6 and near
    # A third click starts a new pair, so triple taps do not turn into endless double clicks.
    last.update(button="" if second else button, time=now,
                x=point[0] if point else None, y=point[1] if point else None)
    return second


def _handle_mouse_button(
    cmd: str, msg: Dict[str, Any], mon: dict
) -> Optional[Dict[str, Any]]:
    if "x" in msg and "y" in msg:
        # Letting go always works, even at a point that makes no sense.
        if not _move_to_message_point(msg, mon) and cmd != "mouse_up":
            return None
        if cmd == "click":
            time.sleep(0.01)
    if cmd == "click":
        count = _numbers(msg, ("count", 1))
        action = "dblclick" if count is not None and count[0] >= 2 else "click"
        if action == "click" and _second_click(_message_button(msg), msg):
            action = "click2"
    else:
        action = "down" if cmd == "mouse_down" else "up"
    ic.mouse_button(_message_button(msg), action)
    return _make_cursor_msg(mon)


def _handle_clipboard(msg: Dict[str, Any]) -> Dict[str, Any]:
    try:
        if msg["type"] == "clipboard_get":
            return {"type": "clipboard", "text": clipboard.get_text()}
        clipboard.set_text(str(msg.get("text", "")))
        return {"type": "clipboard_saved", "ok": True}
    except clipboard.ClipboardError:
        return {"type": "error", "code": "clipboard_unavailable"}


def handle_input_command(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Execute a client input command synchronously in a worker thread."""
    cmd = msg.get("type", "")
    if state.view_only and cmd != "config":
        return None
    mon = state.current_monitor_rect()

    if cmd == "move_abs":
        return _make_cursor_msg(mon) if _move_to_message_point(msg, mon) else None
    elif cmd == "move_rel":
        delta = _numbers(msg, ("dx", 0), ("dy", 0))
        if delta is None:
            return None
        ic.move_rel(_clamp(delta[0], -500.0, 500.0), _clamp(delta[1], -500.0, 500.0))
        return _make_cursor_msg(mon)
    elif cmd in {"click", "mouse_down", "mouse_up"}:
        return _handle_mouse_button(cmd, msg, mon)
    elif cmd == "scroll":
        delta = _numbers(msg, ("dx", 0), ("dy", 0))
        if delta is None:
            return None
        ic.scroll(
            dx=int(_clamp(delta[0], -1200, 1200)), dy=int(_clamp(delta[1], -1200, 1200))
        )
    elif cmd in {"clipboard_get", "clipboard_set"}:
        return _handle_clipboard(msg)
    elif cmd == "type":
        text = str(msg.get("text", ""))[:4096]
        ic.type_text(text)
    elif cmd == "key":
        ic.press_key(str(msg.get("key", "")))
    elif cmd == "hotkey":
        keys = msg.get("keys", [])
        if isinstance(keys, list):
            allowed_keys = {
                "ctrl", "control", "alt", "shift", "win", "meta",
                "tab", "enter", "return", "escape", "esc", "backspace", "space", "printscreen",
                "delete", "home", "end", "pageup", "pagedown",
                "left", "right", "up", "down", "f1", "f2", "f3",
                "f4", "f5", "f6", "f7", "f8", "f9", "f10", "f11", "f12",
            } | set("abcdefghijklmnopqrstuvwxyz0123456789")
            safe_keys = [str(k).lower() for k in keys[:8] if str(k).lower() in allowed_keys]
            if safe_keys:
                ic.hotkey(safe_keys)
    elif cmd == "open_url":
        url = str(msg.get("url", "")).strip()[:2048]
        try:
            parsed = urlparse(url if "://" in url else "https://" + url)
            parsed.port
        except ValueError:
            return None
        if (
            parsed.scheme.lower() in {"http", "https"}
            and parsed.hostname
            and not parsed.username
            and not parsed.password
        ):
            ic.open_url(parsed.geturl())
    elif cmd == "config":
        for key, low, high, attribute in (
            ("quality", 20, 95, "quality"),
            ("fps", 5, 45, "fps"),
            ("max_width", 480, 1920, "max_width"),
        ):
            if key in msg:
                try:
                    value = int(float(msg[key]))
                    setattr(state, attribute, max(low, min(high, value)))
                except (TypeError, ValueError, OverflowError):
                    pass
        if "detail" in msg:
            try:
                state.detail = max(0, min(SHARP_MAX_WIDTH, int(float(msg["detail"]))))
            except (TypeError, ValueError, OverflowError):
                pass
        if isinstance(msg.get("draw_server_cursor"), bool):
            state.draw_server_cursor = bool(msg["draw_server_cursor"])
        if "monitor" in msg:
            try:
                mons = state.get_monitors()
                m_idx = int(msg["monitor"])
                if 0 <= m_idx < len(mons) and m_idx != state.active_monitor:
                    state.active_monitor = m_idx
                    for session in list(state.clients):  # The picture is shared: tell every phone.
                        if session.info.get("mode") != "files":
                            session.post({"type": "meta", "active_monitor": m_idx})
            except (TypeError, ValueError, OverflowError):
                pass
        state.notify()
        return {
            "type": "meta",
            "active_monitor": state.active_monitor,
            "quality": state.quality,
            "fps": state.fps,
            "max_width": state.max_width,
            "draw_server_cursor": state.draw_server_cursor,
        }
    return None


HANDSHAKE_SECONDS = 10
HANDSHAKE_MESSAGE_LIMIT = 512
MAX_HANDSHAKES = 8
MAX_HANDSHAKES_PER_DEVICE = 2
_handshakes: Dict[str, int] = {}


async def _accept_if_allowed(ws: WebSocket, outdated: bool) -> bool:
    if not security.origin_allowed(ws.headers.get("origin"), ws.headers.get("host")):
        await ws.close(code=1008)
        return False
    await ws.accept()
    if outdated:
        # The PIN must never travel in the address again: send the page off to reload.
        await ws.close(code=CLOSE_OUTDATED, reason="outdated")
        return False
    device = ws.client.host if ws.client else "unknown"
    wait_seconds = pin_guard.retry_after(device)
    if wait_seconds:
        await ws.close(code=CLOSE_LOCKED, reason=str(wait_seconds))
        return False
    return True


def _pc_half(pin: str, theirs: bytes) -> Tuple[bytes, "securelink.Keys"]:
    spake = securelink.Spake(pin, phone=False)
    return spake.message, spake.finish(theirs)


async def _small_text(ws: WebSocket) -> str:
    message = await asyncio.wait_for(ws.receive(), HANDSHAKE_SECONDS)
    if message.get("type") == "websocket.disconnect":
        raise WebSocketDisconnect(message.get("code", 1000))
    text = message.get("text")
    if not isinstance(text, str) or len(text) > HANDSHAKE_MESSAGE_LIMIT:
        raise ValueError("not a handshake message")
    return text


async def _secure_handshake(ws: WebSocket) -> Optional["securelink.Channel"]:
    """The phone proves it knows the PIN without sending it, and both get a fresh key.

    None if it failed; the socket is closed then. Each attempt is counted as a wrong
    PIN before the computer answers and taken back only once the PIN is proven, so
    guesses in parallel, junk, or walking away all count the same as a wrong PIN.
    """
    device = ws.client.host if ws.client else "unknown"
    running = sum(_handshakes.values())
    if running >= MAX_HANDSHAKES or _handshakes.get(device, 0) >= MAX_HANDSHAKES_PER_DEVICE:
        await _close_quietly(ws, 1013)
        return None
    _handshakes[device] = _handshakes.get(device, 0) + 1
    counted = proven = False
    try:
        hello = json.loads(await _small_text(ws))
        if not isinstance(hello, dict) or hello.get("type") != "spake":
            raise ValueError("not a handshake")
        wait_seconds = pin_guard.retry_after(device)
        if wait_seconds:
            await ws.close(code=CLOSE_LOCKED, reason=str(wait_seconds))
            return None
        pin_guard.record_failure(device)
        counted = True
        theirs = bytes.fromhex(str(hello.get("t", "")))
        securelink.decode(theirs)  # Cheap check before any curve math
        message, keys = await asyncio.get_running_loop().run_in_executor(
            None, _pc_half, state.pin, theirs
        )
        await ws.send_text(json.dumps({
            "type": "spake", "s": message.hex(), "confirm": keys.pc_proof.hex(),
        }))
        reply = json.loads(await _small_text(ws))
        supplied = str(reply.get("confirm", "")) if isinstance(reply, dict) else ""
        proven = hmac.compare_digest(
            supplied.encode("utf-8", "replace"), keys.phone_proof.hex().encode()
        )
    except (WebSocketDisconnect, asyncio.TimeoutError, ValueError, TypeError, KeyError, RuntimeError):
        pass
    finally:
        _handshakes[device] -= 1
        if not _handshakes[device]:
            del _handshakes[device]
    if proven:
        pin_guard.forgive(device)
        return securelink.Channel.for_pc(keys)
    await _close_quietly(ws, CLOSE_BAD_PIN if counted else 1008)
    return None


class WebSocketTransport:
    """The local connection, in the same shape as remote.ChannelTransport."""

    kind = "local"

    def __init__(self, ws: WebSocket):
        self.ws = ws

    async def receive(self) -> Tuple[str, Any]:
        message = await self.ws.receive()
        if message.get("type") == "websocket.disconnect":
            raise WebSocketDisconnect(message.get("code", 1000))
        if message.get("text") is not None:
            return "text", message["text"]
        return "bytes", message.get("bytes") or b""

    async def send_text(self, text: str) -> None:
        await self.ws.send_text(text)

    async def send_bytes(self, data: bytes) -> None:
        await self.ws.send_bytes(data)


class SecureTransport(WebSocketTransport):
    """The same connection, with everything encrypted and numbered (see securelink)."""

    def __init__(self, ws: WebSocket, channel: "securelink.Channel"):
        super().__init__(ws)
        self.channel = channel
        self.tampered = False
        self._sending = asyncio.Lock()

    async def receive(self) -> Tuple[str, Any]:
        kind, data = await super().receive()
        try:
            if kind != "bytes":
                raise ValueError("plain text")
            sealed_kind, payload = self.channel.open(data)
        except ValueError:
            # Not sent by the phone that proved the PIN: end the connection.
            self.tampered = True
            raise WebSocketDisconnect(1008)
        if sealed_kind == securelink.TEXT:
            return "text", payload.decode("utf-8", "replace")
        return "bytes", payload

    async def send_text(self, text: str) -> None:
        await self._send(securelink.TEXT, text.encode("utf-8"))

    async def send_bytes(self, data: bytes) -> None:
        await self._send(securelink.BYTES, bytes(data))

    async def _send(self, kind: int, payload: bytes) -> None:
        # Numbers must leave in order, so sealing and sending happen as one step.
        async with self._sending:
            await self.ws.send_bytes(self.channel.seal(kind, payload))


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket, pin: Optional[str] = Query(default=None), mode: str = Query(default="")):
    if not await _accept_if_allowed(ws, outdated=pin is not None):
        return
    channel = await _secure_handshake(ws)
    if channel is None:
        return
    transport = SecureTransport(ws, channel)
    device = ws.client.host if ws.client else ""
    info = {"kind": "local", "name": device, "device": "", "mode": "files" if mode == "files" else "screen"}
    if not await _local_approval(ws, transport, device, info["mode"]):
        return
    code = await run_client(transport, info)
    if transport.tampered:
        code = 1008
    if code is not None:
        try:
            await ws.close(code=code)
        except RuntimeError:
            pass


# Same-network devices that someone here let in recently: (address, browser, mode) -> time.
_local_approved: Dict[Tuple[str, str, str], float] = {}
# Addresses refused a moment ago: they wait before they may ask again.
_local_refused: Dict[str, float] = {}
_local_asking: Dict[str, asyncio.Lock] = {}
LOCAL_RETRY_SECONDS = 20


def _browser_tag(ws: WebSocket) -> str:
    agent = ws.headers.get("user-agent", "")[:400]
    return hashlib.sha256(agent.encode("utf-8", "replace")).hexdigest()[:16]


async def _until_gone(transport: "WebSocketTransport") -> None:
    """Returns when the waiting phone leaves, so it cannot hold the question open."""
    while True:
        await transport.receive()  # Raises once it is gone; messages meanwhile are dropped.


async def _local_approval(ws: WebSocket, transport: "WebSocketTransport", address: str, mode: str) -> bool:
    """With "ask for same-network phones" on, someone here must say yes first."""
    if not state.remote_settings.ask_local or state.approve_device is None:
        return True
    now = time.monotonic()
    for key, when in list(_local_approved.items()):
        if now - when > remote.RECONNECT_GRACE:
            _local_approved.pop(key, None)
    for key, when in list(_local_refused.items()):
        if now - when > LOCAL_RETRY_SECONDS:
            _local_refused.pop(key, None)
    # Behind a proxy every device has the proxy's address, so nothing is remembered.
    remember = address not in ("", "127.0.0.1", "::1", "localhost")
    tag = _browser_tag(ws)
    if remember and any((address, tag, m) in _local_approved for m in (mode, "screen")):
        _local_approved[(address, tag, mode)] = now  # A dropped Wi-Fi comes straight back.
        return True
    lock = _local_asking.get("lock")
    if lock is None:
        lock = _local_asking["lock"] = asyncio.Lock()
    if lock.locked() or address in _local_refused:  # One question at a time; no pestering.
        await _close_quietly(ws, remote.CLOSE_BUSY)
        return False
    async with lock:
        asking = gone = None
        try:
            await transport.send_text(json.dumps({"type": "waiting", "seconds": remote.APPROVAL_SECONDS}))
            asking = asyncio.ensure_future(asyncio.wait_for(
                state.approve_device({
                    "name": address, "mode": mode, "pairing": False, "access": "all", "local": True,
                }),
                timeout=remote.APPROVAL_SECONDS,
            ))
            gone = asyncio.ensure_future(_until_gone(transport))
            await asyncio.wait([asking, gone], return_when=asyncio.FIRST_COMPLETED)
            allowed = asking.done() and not asking.cancelled() and asking.exception() is None and asking.result()
        except (WebSocketDisconnect, RuntimeError):
            allowed = False
        finally:
            for task in (asking, gone):
                if task is not None:
                    task.cancel()
            await asyncio.gather(*(t for t in (asking, gone) if t is not None), return_exceptions=True)
    if not allowed:
        _local_refused[address] = time.monotonic()
        await _close_quietly(ws, remote.CLOSE_REJECTED)
        return False
    if remember:
        _local_approved[(address, tag, mode)] = time.monotonic()
    return True


async def _close_quietly(ws: WebSocket, code: int) -> None:
    try:
        await ws.close(code=code)
    except RuntimeError:
        pass


async def run_client(transport, info: Dict[str, str]) -> Optional[int]:
    """Serve one phone until it leaves. Returns a close code if we sent it away."""
    session = ClientSession(asyncio.get_running_loop())
    session.info = dict(info)
    session.info.setdefault("mode", "screen")
    session.transfers = features.SessionFiles(
        files_only=session.info["mode"] == "files", device_name=str(session.info.get("name") or ""))
    state.clients.add(session)
    state.notify()
    state.emit("connected", session.info)
    try:
        await _run_session(transport, session)
    except (WebSocketDisconnect, remote.RemoteClosed, RuntimeError):
        pass  # The phone left, or the connection closed while we were sending.
    finally:
        state.clients.discard(session)
        for task in list(session.tasks):
            task.cancel()
        session.transfers.close(state.files)
        # Queued behind any command still running, so "up" always comes last.
        _input_executor.submit(session.release_buttons)
        state.notify()
        state.emit("disconnected", session.info)
    return session.close_code


def _session_meta(session: ClientSession) -> Dict[str, Any]:
    settings = state.remote_settings
    wake = state.features.wake_info
    files_only = session.info.get("mode") == "files"
    device = settings.devices.get(session.info.get("device", ""), {})
    return {
        "features": (
            ["files", "wake", "stats"] if files_only or state.watching(session)
            else ["files", "power", "wake", "stats"]
        ),
        "mode": session.info.get("mode", "screen"),
        "access": device.get("access", "all"),
        "unattended": device.get("unattended", "off"),
        "connection": session.info.get("kind", "local"),
        "pc_id": settings.pc_id if settings.enabled else "",
        "relay": settings.relay if settings.enabled else "",
        "wake": {"mac": wake.get("mac", ""), "broadcast": wake.get("broadcast", "")},
        "public_ip": state.agent.public_ip if state.agent else "",
    }


async def _run_session(transport, session: ClientSession) -> None:
    # Send initial metadata
    mons = state.get_monitors()
    send_lock = asyncio.Lock()

    async def safe_send_text(payload: str) -> None:
        async with send_lock:
            await transport.send_text(payload)

    async def safe_send_bytes(data: bytes) -> None:
        async with send_lock:
            await transport.send_bytes(data)

    session.send_text = safe_send_text

    if session.info.get("mode") == "files":
        await safe_send_text(json.dumps({
            "type": "meta",
            "view_only": state.view_only,  # Files-only: view-only mode switches files off.
            "hostname": socket.gethostname(),
            **_session_meta(session),
        }))
        runner = asyncio.create_task(features.run_files_only(
            transport.receive, state.features, session.transfers,
            safe_send_text, safe_send_bytes, session.tasks,
        ))
        closed = asyncio.create_task(session.closed.wait())
        try:
            await asyncio.wait([runner, closed], return_when=asyncio.FIRST_COMPLETED)
        finally:
            for task in (runner, closed):
                task.cancel()
            # The phone leaving ends the runner with an error; that is the normal way out.
            await asyncio.gather(runner, closed, return_exceptions=True)
        return

    await safe_send_text(
        json.dumps(
            {
                "type": "meta",
                "view_only": state.watching(session),
                "hostname": socket.gethostname(),
                "monitors": [
                    {
                        "index": i,
                        "label": "Tüm Ekranlar" if i == 0 else f"Ekran {i}",
                        "width": m["width"],
                        "height": m["height"],
                        "left": m["left"],
                        "top": m["top"],
                    }
                    for i, m in enumerate(mons)
                ],
                "active_monitor": state.active_monitor,
                "quality": state.quality,
                "fps": state.fps,
                "max_width": state.max_width,
                "draw_server_cursor": state.draw_server_cursor,
                **_session_meta(session),
            }
        )
    )

    last_sent_cursor: Optional[Tuple[int, int]] = None
    try:
        init_pos = ic.get_cursor_pos_opt()
    except (PermissionError, RuntimeError) as exc:
        await safe_send_text(json.dumps(_input_error(exc)))
        return
    init_cursor_msg = _make_cursor_msg(state.current_monitor_rect(), pos=init_pos)
    if init_cursor_msg is not None:
        last_sent_cursor = init_pos
        await safe_send_text(json.dumps(init_cursor_msg))

    stop_event = asyncio.Event()
    ack_event = asyncio.Event()
    ack_event.set()  # Allow first frame immediately

    plan = FramePlan()

    async def stream_frames():
        nonlocal last_sent_cursor
        loop = asyncio.get_running_loop()
        next_grab: Optional[asyncio.Future] = None
        behind = False
        while not stop_event.is_set():
            # Wait for client to finish rendering previous frame (prevents bufferbloat/lag!)
            try:
                await asyncio.wait_for(ack_event.wait(), timeout=1.0)
            except asyncio.TimeoutError:
                pass
            if stop_event.is_set():
                break
            if session.video_off:
                # Nothing is captured or sent while the phone wants no picture.
                await asyncio.sleep(0.25)
                continue
            ack_event.clear()

            t0 = time.perf_counter()
            grab = await (next_grab or loop.run_in_executor(_grab_executor, grab_screen))
            next_grab = None
            if grab is None:
                ack_event.set()
                await asyncio.sleep(0.2)
                continue
            if behind:
                # Too slow for the target rate: grab the next frame while encoding.
                next_grab = loop.run_in_executor(_grab_executor, grab_screen)
            try:
                action = await loop.run_in_executor(_encode_executor, plan.decide, grab)
                if action == "fast":
                    await safe_send_bytes(
                        await loop.run_in_executor(_encode_executor, encode_jpeg, grab)
                    )
                elif action == "sharp":
                    width = sharp_width(grab, state.detail)
                    await safe_send_bytes(
                        await loop.run_in_executor(_encode_executor, encode_sharp, grab, width)
                    )
                else:
                    ack_event.set()
                # Stream cursor position whenever it changes (including physical mouse moves)
                cur_pos = ic.get_cursor_pos_opt()
                if cur_pos is not None and cur_pos != last_sent_cursor:
                    cursor_msg = _make_cursor_msg(state.current_monitor_rect(), pos=cur_pos)
                    if cursor_msg is not None:
                        last_sent_cursor = cur_pos
                        await safe_send_text(json.dumps(cursor_msg))
            except Exception:
                stop_event.set()
                break
            target_interval = 1.0 / max(1, state.fps)
            elapsed = time.perf_counter() - t0
            sleep_time = target_interval - elapsed
            behind = sleep_time <= 0.002
            if not behind:
                await asyncio.sleep(sleep_time)

    async def receive_commands():
        nonlocal last_sent_cursor
        loop = asyncio.get_running_loop()
        try:
            while not stop_event.is_set():
                kind, raw = await transport.receive()
                session.last_heard = time.monotonic()
                if kind == "bytes":
                    await state.features.receive_chunk(raw, session.transfers, safe_send_text)
                    continue
                try:
                    msg = json.loads(raw)
                except (ValueError, RecursionError):
                    continue
                if not isinstance(msg, dict):
                    continue
                if msg.get("type") == "power" and state.watching(session) and not state.view_only:
                    await safe_send_text(json.dumps({
                        "type": "power_error", "action": msg.get("action"), "code": "watch_only",
                    }))
                    continue
                if features.owns(msg):
                    handled = state.features.handle(
                        msg, session.transfers, safe_send_text, safe_send_bytes
                    )
                    if features.must_wait(msg):
                        await handled  # Upload steps must stay in order.
                    else:
                        task = asyncio.create_task(handled)
                        session.tasks.add(task)
                        task.add_done_callback(session.tasks.discard)
                    continue

                mtype = msg.get("type")
                if mtype == "ack":
                    ack_event.set()
                    continue

                if mtype == "ping":
                    await safe_send_text(json.dumps({"type": "pong", "t": msg.get("t")}))
                    continue

                if mtype == "video":
                    # Only ever less: switching the picture off or back on, nothing else.
                    session.video_off = msg.get("on") is False
                    if not session.video_off:
                        plan.redo_sharp()
                        ack_event.set()
                    continue

                if state.watching(session):
                    if mtype != "config":
                        continue  # Watching: no mouse, keys or clipboard.
                    if not state.view_only:
                        # A watch-only phone shares the picture with others: it may only
                        # say how sharp it can show it, not change the screen or quality.
                        msg = {k: v for k, v in msg.items() if k in ("type", "detail")}
                if mtype == "config":
                    if "detail" in msg:
                        plan.redo_sharp()  # The phone zoomed: send the sharp picture again.
                else:
                    plan.touched()
                try:
                    reply = await loop.run_in_executor(_input_executor, session.run_input, msg)
                except (PermissionError, RuntimeError):
                    raise
                except Exception:
                    # One bad command must not drop the whole connection.
                    logger.exception("Input command failed")
                    continue
                if reply:
                    if reply.get("type") == "cursor":
                        last_sent_cursor = ic.get_cursor_pos_opt()
                    await safe_send_text(json.dumps(reply))
        except (WebSocketDisconnect, remote.RemoteClosed):
            stop_event.set()
        except (PermissionError, RuntimeError) as exc:
            await safe_send_text(json.dumps(_input_error(exc)))
        finally:
            stop_event.set()

    async def watch_held_buttons():
        while not stop_event.is_set():
            await asyncio.sleep(1)
            session.release_if_silent()

    tasks = [
        asyncio.create_task(stream_frames()),
        asyncio.create_task(receive_commands()),
        asyncio.create_task(watch_held_buttons()),
        asyncio.create_task(session.closed.wait()),
    ]
    try:
        await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    finally:
        stop_event.set()
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)


async def _remote_session(transport, info: Dict[str, str]) -> Optional[int]:
    return await run_client(transport, info)


def _load_wake_info() -> None:
    import power

    try:
        state.features.wake_info = power.check_wake_readiness(get_local_ip())
    except Exception:
        logger.exception("Wake check failed")


@app.on_event("startup")
async def _start_background_work() -> None:
    loop = asyncio.get_running_loop()
    state.agent = remote.RemoteAgent(
        state.remote_settings,
        _remote_session,
        save=lambda: state.save_settings(),
        approve=lambda name: state.approve_device(name) if state.approve_device else _yes(),
        on_change=state.notify,
    )
    state.agent.start(loop)
    loop.run_in_executor(None, _load_wake_info)


async def _yes() -> bool:
    return True


# Serve mobile-web UI so phone browser or PWA can also connect directly
if MOBILE_WEB_DIR.exists():
    # Phones must ask for a newer design after DeskLink is updated.
    NO_CACHE = {"Cache-Control": "no-cache"}

    class FreshStaticFiles(StaticFiles):
        def file_response(self, *args, **kwargs):
            response = super().file_response(*args, **kwargs)
            response.headers.update(NO_CACHE)
            return response

    app.mount("/assets", FreshStaticFiles(directory=str(MOBILE_WEB_DIR)), name="assets")

    @app.get("/")
    async def serve_index():
        return FileResponse(str(MOBILE_WEB_DIR / "index.html"), headers=NO_CACHE)

    @app.get("/manifest.json")
    async def serve_manifest():
        return FileResponse(str(MOBILE_WEB_DIR / "manifest.json"))


if __name__ == "__main__":
    import uvicorn

    ip = get_local_ip()
    print(f"========================================")
    print(f"  DeskLink Sunucusu Baslatildi!")
    print(f"  Adres : http://{ip}:{state.port}")
    print(f"  PIN   : {state.pin}")
    print(f"  Limit : SINIRSIZ (Zaman asimi yok)")
    print(f"========================================")
    uvicorn.run(app, host="0.0.0.0", port=state.port, log_level="warning")
