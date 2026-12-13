"""Phone requests for files, power and waking other computers.

These work the same over the local WebSocket and the remote data channel.
File data travels as binary messages that start with a 4-byte tag and a
4-byte transfer id, so the phone can tell them apart from screen frames
(which are JPEG images and always start with FF D8).
"""

import asyncio
import json
import logging
import struct
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Awaitable, Callable, Dict, Optional

import files
import power
import system_stats

logger = logging.getLogger("desklink.features")

DOWNLOAD_TAG = b"DLF1"
UPLOAD_TAG = b"DLU1"
MAX_DOWNLOADS = 3
MAX_UPLOADS = 3
_io = ThreadPoolExecutor(max_workers=2, thread_name_prefix="desklink-files")

Send = Callable[[str], Awaitable[None]]
SendBytes = Callable[[bytes], Awaitable[None]]


def transfer_id(raw: object) -> Optional[int]:
    try:
        value = int(raw)
    except (TypeError, ValueError, OverflowError):
        return None
    return value if 0 < value < 2**31 else None


def pack(tag: bytes, ident: int, data: bytes) -> bytes:
    return tag + struct.pack(">I", ident) + data


def unpack(data: bytes):
    if len(data) < 8:
        return None, None, b""
    return data[:4], struct.unpack(">I", data[4:8])[0], data[8:]


class SessionFiles:
    """Transfers belonging to one connected phone."""

    def __init__(self, files_only: bool = False, device_name: str = "") -> None:
        self.device_name = device_name
        self.downloads: Dict[int, asyncio.Task] = {}
        self.uploads: Dict[int, files.Upload] = {}
        # A files-only connection can move files (and wake another computer), nothing else.
        self.files_only = files_only

    def close(self, service: files.FileService) -> None:
        for task in self.downloads.values():
            task.cancel()
        for upload in self.uploads.values():
            _io.submit(service.abort_upload, upload)
        self.downloads.clear()
        self.uploads.clear()


class Features:
    def __init__(self, service: files.FileService, view_only: Callable[[], bool]):
        self.files = service
        self.view_only = view_only
        self.wake_info: Dict[str, Any] = {}
        self._wakes: list = []
        self.on_file_received: Callable[[str], None] = lambda path: None
        self.stats = system_stats.SystemStats()

    async def _run(self, func, *args):
        return await asyncio.get_running_loop().run_in_executor(_io, func, *args)

    async def handle(
        self, msg: Dict[str, Any], transfers: SessionFiles, send: Send, send_bytes: SendBytes
    ) -> bool:
        """Answer the message if it is one of ours. False means "not mine"."""
        kind = str(msg.get("type", ""))
        if not (kind.startswith("fs_") or kind in ("power", "wake", "stats")):
            return False
        req = msg.get("req")

        async def reply(payload: Dict[str, Any]) -> None:
            if req is not None:
                payload["req"] = req
            await send(json.dumps(payload))

        if kind == "stats":  # Only numbers, so anyone connected may read them.
            await reply(await self._run(self.stats.snapshot))
            return True
        if self.view_only():
            await reply({"type": "fs_error", "op": kind, "code": "view_only", "id": msg.get("id")})
            return True
        # Files-only connections may still ask this computer to wake another one at home.
        if transfers.files_only and kind == "power":
            await reply({"type": "power_error", "action": msg.get("action"), "code": "files_only"})
            return True
        try:
            await self._dispatch(kind, msg, transfers, reply, send, send_bytes)
        except files.FileAccessError as exc:
            await reply({"type": "fs_error", "op": kind, "code": exc.code, "id": msg.get("id")})
        except power.PowerError as exc:
            await reply({"type": "power_error", "action": msg.get("action"), "code": exc.code})
        except OSError:
            logger.exception("File request failed")
            await reply({"type": "fs_error", "op": kind, "code": "io", "id": msg.get("id")})
        return True

    async def _dispatch(self, kind, msg, transfers, reply, send, send_bytes) -> None:
        if kind == "fs_roots":
            await reply({
                "type": "fs_roots", "enabled": self.files.enabled, "roots": self.files.public_roots(),
                **self.files.permissions(),
            })
        elif kind == "fs_list":
            listing = await self._run(self.files.list_dir, msg.get("root"), msg.get("path", ""))
            await reply({"type": "fs_list", **listing})
        elif kind == "fs_recent":
            await reply({"type": "fs_recent", "entries": await self._run(self.files.recent)})
        elif kind == "fs_search":
            query = str(msg.get("query", ""))[:100]
            found = await self._run(self.files.search, query)
            await reply({"type": "fs_search", "query": query, "entries": found})
        elif kind == "fs_get":
            await self._start_download(msg, transfers, send, send_bytes)
        elif kind == "fs_cancel":
            task = transfers.downloads.pop(transfer_id(msg.get("id")) or 0, None)
            if task:
                task.cancel()
        elif kind == "fs_put":
            await self._start_upload(msg, transfers, reply)
        elif kind == "fs_put_end":
            await self._finish_upload(msg, transfers, reply)
        elif kind == "fs_backup_check":
            missing = await self._run(self.files.backup_missing, transfers.device_name, msg.get("items"))
            await reply({"type": "fs_backup_missing", "keys": missing})
        elif kind == "fs_mkdir":
            made = await self._run(self.files.make_folder, msg.get("root"), msg.get("path", ""), msg.get("name"))
            await reply({"type": "fs_made", **made})
        elif kind == "fs_put_cancel":
            upload = transfers.uploads.pop(transfer_id(msg.get("id")) or 0, None)
            if upload:
                await self._run(self.files.abort_upload, upload)
        elif kind == "power":
            await self._power(str(msg.get("action", "")), reply)
        elif kind == "wake":
            if self._wake_limited():
                raise power.PowerError("busy")
            targets = power.wake_targets(msg.get("broadcast"), self.wake_info.get("broadcast"))
            count = await self._run(power.send_magic_packet, str(msg.get("mac", "")), targets)
            await reply({"type": "wake_sent", "mac": power.normalize_mac(msg.get("mac")), "count": count})
        else:
            raise files.FileAccessError("unknown")

    def _wake_limited(self) -> bool:
        """A few wake signals a minute is plenty; more would only flood the network."""
        now = time.monotonic()
        self._wakes = [t for t in self._wakes if now - t < 60]
        if len(self._wakes) >= 6:
            return True
        self._wakes.append(now)
        return False

    async def _power(self, action: str, reply) -> None:
        if action not in power.ACTIONS:
            raise power.PowerError("bad_action")
        delay = power.DELAY_SECONDS if action in ("restart", "shutdown") else 0
        if action in ("sleep", "hibernate"):
            # Answer first: once asleep, the computer cannot reply.
            await reply({"type": "power_done", "action": action, "delay": 0})
            await asyncio.sleep(1.0)
            await self._run(power.run_action, action)
            return
        await self._run(power.run_action, action)
        await reply({"type": "power_done", "action": action, "delay": delay})

    async def _start_download(self, msg, transfers: SessionFiles, send: Send, send_bytes: SendBytes) -> None:
        ident = transfer_id(msg.get("id"))
        if ident is None or ident in transfers.downloads:
            raise files.FileAccessError("bad_id")
        if len(transfers.downloads) >= MAX_DOWNLOADS:
            raise files.FileAccessError("busy")
        path, size = await self._run(self.files.open_for_reading, msg.get("root"), msg.get("path"))
        await send(json.dumps({"type": "fs_file", "id": ident, "name": path.name, "size": size}))

        async def stream() -> None:
            try:
                handle = await self._run(open, path, "rb")
                try:
                    sent = 0
                    while True:
                        chunk = await self._run(handle.read, files.CHUNK_BYTES)
                        if not chunk:
                            break
                        await send_bytes(pack(DOWNLOAD_TAG, ident, chunk))
                        sent += len(chunk)
                finally:
                    handle.close()
                await send(json.dumps({"type": "fs_done", "id": ident, "size": sent}))
            except asyncio.CancelledError:
                raise
            except OSError:
                await send(json.dumps({"type": "fs_error", "op": "fs_get", "code": "io", "id": ident}))
            except Exception:
                pass  # The phone left mid-transfer.
            finally:
                transfers.downloads.pop(ident, None)

        transfers.downloads[ident] = asyncio.get_running_loop().create_task(stream())

    async def _start_upload(self, msg, transfers: SessionFiles, reply) -> None:
        ident = transfer_id(msg.get("id"))
        if ident is None or ident in transfers.uploads:
            raise files.FileAccessError("bad_id")
        if len(transfers.uploads) >= MAX_UPLOADS:
            raise files.FileAccessError("busy")
        if msg.get("backup") is True:
            upload = await self._run(
                self.files.start_backup, msg.get("name"), msg.get("size"), transfers.device_name,
                msg.get("taken"), msg.get("key"),
            )
        else:
            upload = await self._run(
                self.files.start_upload, msg.get("name"), msg.get("size"), msg.get("root"), msg.get("path"),
                msg.get("dir"),
            )
        transfers.uploads[ident] = upload
        await reply({"type": "fs_put_ready", "id": ident})

    async def receive_chunk(self, data: bytes, transfers: SessionFiles, send: Send) -> None:
        tag, ident, body = unpack(data)
        upload = transfers.uploads.get(ident) if tag == UPLOAD_TAG else None
        if upload is None:
            return
        try:
            await self._run(self.files.write_chunk, upload, body)
        except (files.FileAccessError, OSError) as exc:
            transfers.uploads.pop(ident, None)
            await self._run(self.files.abort_upload, upload)
            code = exc.code if isinstance(exc, files.FileAccessError) else "io"
            await send(json.dumps({"type": "fs_error", "op": "fs_put", "code": code, "id": ident}))

    async def _finish_upload(self, msg, transfers: SessionFiles, reply) -> None:
        ident = transfer_id(msg.get("id"))
        upload = transfers.uploads.pop(ident or 0, None)
        if upload is None:
            raise files.FileAccessError("bad_id")
        final = await self._run(self.files.finish_upload, upload)
        if upload.backup_key:
            await self._run(self.files.remember_backup, upload)
        else:
            self.files.record_received(final, upload.size, transfers.device_name)
        await reply({"type": "fs_saved", "id": ident, "name": final.name, "folder": final.parent.name})
        try:
            self.on_file_received(str(final))
        except Exception:
            pass


async def run_files_only(
    receive: Callable[[], Awaitable[Any]],
    features: "Features",
    transfers: SessionFiles,
    send: Send,
    send_bytes: SendBytes,
    tasks: set,
) -> None:
    """Serve a files-only connection: no screen, mouse, keys or power, only files and wake.

    Returns when the phone leaves (receive raises).
    """
    while True:
        kind, raw = await receive()
        if kind == "bytes":
            await features.receive_chunk(raw, transfers, send)
            continue
        try:
            msg = json.loads(raw)
        except (ValueError, RecursionError):
            continue
        if not isinstance(msg, dict):
            continue
        if msg.get("type") == "ping":
            await send(json.dumps({"type": "pong", "t": msg.get("t")}))
            continue
        if not owns(msg):
            continue  # Screen and input commands do nothing here.
        handled = features.handle(msg, transfers, send, send_bytes)
        if must_wait(msg):
            await handled
        else:
            task = asyncio.create_task(handled)
            tasks.add(task)
            task.add_done_callback(tasks.discard)


def owns(msg: Dict[str, Any]) -> bool:
    kind = str(msg.get("type", ""))
    return kind.startswith("fs_") or kind in ("power", "wake", "stats")


def must_wait(msg: Dict[str, Any]) -> bool:
    """Upload steps and their data must be handled in the order they came."""
    return msg.get("type") in ("fs_put", "fs_put_end", "fs_put_cancel")
