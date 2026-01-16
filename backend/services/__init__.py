"""Services module for Aware backend."""

# Lazy imports to avoid dependency issues during testing
def __getattr__(name):
    if name == "MemoryService":
        from .memory import MemoryService
        return MemoryService
    elif name == "UserTaskMemory":
        from .memory import UserTaskMemory
        return UserTaskMemory
    elif name == "Memory":
        from .memory import Memory
        return Memory
    elif name == "RoomManager":
        from .room_manager import RoomManager
        return RoomManager
    elif name == "UserSession":
        from .room_manager import UserSession
        return UserSession
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = ["MemoryService", "UserTaskMemory", "Memory", "RoomManager", "UserSession"]
