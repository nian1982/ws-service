from __future__ import annotations

from typing import Any
from .transport import WebSocketTransport


class ConnectionManager:
    def __init__(self) -> None:
        self._rooms: dict[str, list[WebSocketTransport]] = {}
        self._user_connections: dict[str, list[WebSocketTransport]] = {}

    async def connect(self, room: str, transport: WebSocketTransport) -> None:
        await transport.accept()
        self._rooms.setdefault(room, []).append(transport)

    def disconnect(self, room: str, transport: WebSocketTransport) -> None:
        conns = self._rooms.get(room, [])
        if transport in conns:
            conns.remove(transport)
        for uid, uconns in list(self._user_connections.items()):
            if transport in uconns:
                uconns.remove(transport)

    async def broadcast(self, room: str, message: dict[str, Any]) -> None:
        conns = self._rooms.get(room, [])
        for transport in conns.copy():
            try:
                await transport.send_json(message)
            except Exception:
                conns.remove(transport)

    async def send_to_user(self, user_id: str, message: dict[str, Any]) -> None:
        conns = self._user_connections.get(user_id, [])
        for transport in conns.copy():
            try:
                await transport.send_json(message)
            except Exception:
                conns.remove(transport)

    def register_user(self, user_id: str, transport: WebSocketTransport) -> None:
        self._user_connections.setdefault(user_id, []).append(transport)
