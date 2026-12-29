"""HTTPS for ``--mode lan``: ends TLS on the network and passes bytes to the local server."""

from __future__ import annotations

import asyncio
import threading
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


async def _copy(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    from penzo_desktop._settings import _FORWARDER

    while data := await reader.read(_FORWARDER["chunk_bytes"]):
        writer.write(data)
        await writer.drain()


class _Forwarder:
    """A TLS listener in a background thread. ``Host`` headers pass through unchanged."""

    def __init__(self, address: str, port: int, target: int, cert: Path, key: Path) -> None:
        self._address, self._port, self._target = address, port, target
        self._cert, self._key = cert, key
        self._connections = 0
        self._loop = asyncio.new_event_loop()
        self._server: asyncio.Server | None = None
        self._thread = threading.Thread(target=self._loop.run_forever, daemon=True)

    def _start(self) -> None:
        """Listen, or raise ``OSError`` if the port cannot be used."""
        import ssl

        from penzo_desktop._settings import _FORWARDER

        context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.load_cert_chain(self._cert, self._key)
        self._server = self._loop.run_until_complete(
            asyncio.start_server(
                self._serve,
                self._address,
                self._port,
                ssl=context,
                ssl_handshake_timeout=_FORWARDER["timeout_seconds"],
            )
        )
        self._port = self._server.sockets[0].getsockname()[1]
        self._thread.start()

    async def _serve(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        from penzo_desktop._settings import _FORWARDER

        inner: asyncio.StreamWriter | None = None
        self._connections += 1
        try:
            if self._connections > _FORWARDER["max_connections"]:
                return
            answer, inner = await asyncio.open_connection("127.0.0.1", self._target)
            copies = [
                asyncio.create_task(_copy(reader, inner)),
                asyncio.create_task(_copy(answer, writer)),
            ]
            done, pending = await asyncio.wait(copies, return_when=asyncio.FIRST_COMPLETED)
            for task in pending:
                task.cancel()
            await asyncio.gather(*done, *pending, return_exceptions=True)
        except OSError:
            pass  # a device that went away is routine
        finally:
            self._connections -= 1
            writer.close()
            if inner is not None:
                inner.close()

    def _stop(self) -> None:
        if not self._thread.is_alive():
            return
        self._loop.call_soon_threadsafe(self._loop.stop)
        from penzo_desktop._settings import _FORWARDER

        self._thread.join(_FORWARDER["timeout_seconds"])
        if self._server is not None:
            self._server.close()
