from dataclasses import dataclass


@dataclass
class WSSettings:
    heartbeat_interval: int = 30
    max_connections_per_room: int = 100
