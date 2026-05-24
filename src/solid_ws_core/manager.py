from __future__ import annotations

import logging
from typing import Any
from .transport import WebSocketTransport

logger = logging.getLogger("solid-ws-core")


class ConnectionManager:
    def __init__(self) -> None:
        self._rooms: dict[str, list[WebSocketTransport]] = {}
        self._user_connections: dict[str, list[WebSocketTransport]] = {}

    async def connect(self, room: str, transport: WebSocketTransport) -> None:
        self._rooms.setdefault(room, []).append(transport)
        logger.info("Conectado a sala '%s' (%d conexiones)", room, len(self._rooms[room]))

    def disconnect(self, room: str, transport: WebSocketTransport) -> None:
        conns = self._rooms.get(room, [])
        if transport in conns:
            conns.remove(transport)
        logger.info(
            "Desconectado de sala '%s' (%d restantes)", room, len(self._rooms.get(room, []))
        )
        for uid, uconns in list(self._user_connections.items()):
            if transport in uconns:
                uconns.remove(transport)
                logger.debug("Usuario '%s' removido de user_connections", uid)

    async def broadcast(self, room: str, message: dict[str, Any]) -> None:
        conns = self._rooms.get(room, [])
        if not conns:
            logger.debug("Broadcast a sala '%s': sin conexiones", room)
            return
        for transport in conns.copy():
            try:
                await transport.send_json(message)
            except Exception:
                conns.remove(transport)
                logger.warning("Broadcast a sala '%s': conexión removida por error", room)
        logger.debug("Broadcast a sala '%s': %d destinatarios", room, len(conns))

    async def send_to_user(self, user_id: str, message: dict[str, Any]) -> None:
        conns = self._user_connections.get(user_id, [])
        if not conns:
            logger.debug("send_to_user '%s': sin conexiones", user_id)
            return
        for transport in conns.copy():
            try:
                await transport.send_json(message)
            except Exception:
                conns.remove(transport)
                logger.warning("send_to_user '%s': conexión removida por error", user_id)
        logger.debug("send_to_user '%s': %d destinatarios", user_id, len(conns))

    def register_user(self, user_id: str, transport: WebSocketTransport) -> None:
        self._user_connections.setdefault(user_id, []).append(transport)
        logger.debug("Usuario '%s' registrado (%d conexiones)", user_id, len(self._user_connections[user_id]))
