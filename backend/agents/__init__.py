"""Agent implementations for Aware."""

# Lazy imports to avoid dependency issues during testing
def __getattr__(name):
    if name == "VoiceAgent":
        from .voice_agent import VoiceAgent
        return VoiceAgent
    elif name == "GUIAgent":
        from .gui_agent import GUIAgent
        return GUIAgent
    elif name == "EnhancedVoiceAgent":
        from .voice_agent_v2 import EnhancedVoiceAgent
        return EnhancedVoiceAgent
    elif name == "DynamicGUIAgent":
        from .dynamic_gui_agent import DynamicGUIAgent
        return DynamicGUIAgent
    elif name == "get_stock_tools":
        from .tools import get_stock_tools
        return get_stock_tools
    elif name == "get_gui_tools":
        from .tools import get_gui_tools
        return get_gui_tools
    elif name == "execute_stock_tool":
        from .tools import execute_stock_tool
        return execute_stock_tool
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "VoiceAgent",
    "GUIAgent",
    "EnhancedVoiceAgent",
    "DynamicGUIAgent",
    "get_stock_tools",
    "get_gui_tools",
    "execute_stock_tool",
]
