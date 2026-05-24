class WebSocketError(Exception):
    """Base WebSocket error."""


class TransportNotConnected(WebSocketError):
    """Transport is not connected."""
