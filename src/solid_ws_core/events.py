from enum import Enum


class EventType(str, Enum):
    LOCKED = "LOCKED"
    UNLOCKED = "UNLOCKED"
    UPDATED = "UPDATED"
    SYNC = "SYNC"
    HEARTBEAT = "HEARTBEAT"
    ERROR = "ERROR"
