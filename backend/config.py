"""Configuration management for Aware backend."""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class LiveKitConfig:
    """LiveKit server configuration."""
    url: str = os.getenv("LIVEKIT_URL", "ws://localhost:7880")
    api_key: str = os.getenv("LIVEKIT_API_KEY", "devkey")
    api_secret: str = os.getenv("LIVEKIT_API_SECRET", "secret")


@dataclass
class HindsightConfig:
    """Hindsight memory service configuration."""
    url: str = os.getenv("HINDSIGHT_URL", "http://localhost:8888")


@dataclass
class LLMConfig:
    """LLM provider configuration."""
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    default_model: str = os.getenv("DEFAULT_LLM_MODEL", "openai/gpt-oss-120b")
    # GUI generation uses gpt-oss-120b via Cerebras through OpenRouter for fast inference
    gui_model: str = os.getenv("GUI_LLM_MODEL", "openai/gpt-oss-120b")


@dataclass
class Config:
    """Main configuration container."""
    livekit: LiveKitConfig
    hindsight: HindsightConfig
    llm: LLMConfig


def get_config() -> Config:
    """Get the application configuration."""
    return Config(
        livekit=LiveKitConfig(),
        hindsight=HindsightConfig(),
        llm=LLMConfig(),
    )
