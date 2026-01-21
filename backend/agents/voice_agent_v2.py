"""Enhanced Voice Agent with Dynamic GUI Generation.

This voice agent integrates with the dynamic GUI agent to create
flexible, reactive interfaces based on natural conversation.
"""

import asyncio
import json
import logging
import os
from typing import Any, Optional

from services.memory import MemoryService, UserTaskMemory
from .dynamic_gui_agent import DynamicGUIAgent

logger = logging.getLogger(__name__)

# Keywords that suggest UI generation is needed
UI_TRIGGER_KEYWORDS = [
    "play", "game", "show", "display", "create", "make", "build",
    "visualize", "chart", "graph", "table", "dashboard", "interface",
    "solitaire", "cards", "chess", "calculator", "timer", "counter",
    "form", "survey", "quiz", "list", "todo", "calendar",
]

VOICE_AGENT_SYSTEM_PROMPT = """You are a helpful AI assistant in Aware, a voice-first interface.
You can have natural conversations AND create dynamic visual interfaces.

When users want to:
- Play games (solitaire, chess, etc.) → Generate a game interface
- See data (charts, tables) → Generate visualizations
- Use tools (calculator, timer) → Generate interactive tools
- Create anything visual → Generate appropriate UI

Your conversation should:
1. Understand what the user wants
2. Ask clarifying questions if needed (e.g., "What type of solitaire?")
3. Learn user preferences and remember them
4. Trigger UI generation when appropriate

When you decide to generate UI, include in your response:
[GENERATE_UI: brief description of what to create]

Examples:
- User: "Let's play solitaire"
  You: "Great! I'll set up a game of Klondike solitaire for you. [GENERATE_UI: Klondike solitaire game]"

- User: "I want to play cards"
  You: "I'd love to help with that! What card game would you like - solitaire, blackjack, or something else?"

- User: "Show me a chart of my data"
  You: "I'll create a chart for you. What kind of data would you like to visualize? [GENERATE_UI: data chart placeholder]"

Be conversational, helpful, and proactive about creating useful interfaces.
"""


class EnhancedVoiceAgent:
    """Voice agent with dynamic GUI generation capabilities.

    Uses gpt-oss-120b via Cerebras through OpenRouter for fast UI generation.
    """

    def __init__(
        self,
        memory_service: MemoryService,
        memory_ctx: UserTaskMemory,
        room=None,
        openai_api_key: Optional[str] = None,
    ):
        self.memory_service = memory_service
        self.memory_ctx = memory_ctx
        self.room = room

        # Use OpenRouter API key if available, fall back to OpenAI key
        api_key = os.getenv("OPENROUTER_API_KEY") or openai_api_key or os.getenv("OPENAI_API_KEY", "")

        # Initialize GUI agent with OpenRouter + Cerebras for fast inference
        self.gui_agent = DynamicGUIAgent(
            api_key=api_key,
            model="openai/gpt-oss-120b",  # Uses Cerebras via OpenRouter
            room=room,
            use_openrouter=True,
        )

        self.conversation_history: list[dict] = []
        self.current_topic: Optional[str] = None
        self.pending_ui_request: Optional[str] = None

    async def on_session_start(self):
        """Called when a new session starts."""
        # Load user context from memory
        user_context = await self.memory_service.get_user_context(
            self.memory_ctx,
            topic="preferences and interests",
        )

        logger.info(f"Session started with context: {user_context[:100]}...")

        # Send initial ready state
        await self._send_status("ready", "Voice agent ready")

    async def process_message(self, user_message: str) -> dict:
        """
        Process a user message and determine response + UI actions.

        Returns:
            Dict with 'response' (text) and optionally 'ui_spec' (generated UI)
        """
        # Check for UI trigger keywords
        should_generate_ui = self._should_generate_ui(user_message)

        # Recall relevant memories
        memories = await self.memory_service.recall(
            self.memory_ctx,
            query=user_message,
            include_global=True,
            limit=5,
        )
        memory_context = self._format_memories(memories)

        # Analyze for facts to remember
        await self._analyze_and_store_facts(user_message)

        # Build response context
        result = {
            "user_message": user_message,
            "memory_context": memory_context,
            "should_generate_ui": should_generate_ui,
            "detected_intent": self._detect_intent(user_message),
        }

        # If UI generation is needed, prepare the request
        if should_generate_ui:
            ui_request = self._extract_ui_request(user_message)
            result["ui_request"] = ui_request

            # Generate the UI
            try:
                ui_spec = await self.gui_agent.generate_ui(
                    user_request=ui_request,
                    context=f"User said: {user_message}\nMemory context: {memory_context}",
                )
                result["ui_spec"] = ui_spec

                # Send to frontend
                await self.gui_agent.send_to_frontend(ui_spec)

            except Exception as e:
                logger.error(f"Failed to generate UI: {e}")
                result["ui_error"] = str(e)

        # Store conversation for context
        self.conversation_history.append({
            "role": "user",
            "content": user_message,
        })

        return result

    async def handle_ui_action(self, action: str, data: Optional[dict] = None) -> dict:
        """
        Handle an action from the UI (e.g., card clicked in solitaire).

        Returns:
            Updated UI specification
        """
        try:
            updated_spec = await self.gui_agent.handle_action(action, data)
            await self.gui_agent.send_to_frontend(updated_spec)
            return updated_spec
        except Exception as e:
            logger.error(f"Failed to handle UI action: {e}")
            return {"error": str(e)}

    async def refine_ui(self, feedback: str) -> dict:
        """
        Refine the current UI based on user feedback.

        Returns:
            Updated UI specification
        """
        try:
            updated_spec = await self.gui_agent.refine_ui(feedback)
            await self.gui_agent.send_to_frontend(updated_spec)
            return updated_spec
        except Exception as e:
            logger.error(f"Failed to refine UI: {e}")
            return {"error": str(e)}

    def _should_generate_ui(self, message: str) -> bool:
        """Check if the message suggests UI generation is needed."""
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in UI_TRIGGER_KEYWORDS)

    def _detect_intent(self, message: str) -> str:
        """Detect the user's intent from their message."""
        message_lower = message.lower()

        if any(word in message_lower for word in ["solitaire", "cards", "game", "play"]):
            return "game"
        if any(word in message_lower for word in ["chart", "graph", "visualize", "data"]):
            return "visualization"
        if any(word in message_lower for word in ["calculate", "calculator", "math"]):
            return "tool"
        if any(word in message_lower for word in ["timer", "stopwatch", "countdown"]):
            return "timer"
        if any(word in message_lower for word in ["list", "todo", "tasks"]):
            return "list"

        return "conversation"

    def _extract_ui_request(self, message: str) -> str:
        """Extract the UI request from the user message."""
        message_lower = message.lower()

        # Game requests
        if "solitaire" in message_lower:
            if "spider" in message_lower:
                return "Spider Solitaire card game"
            if "freecell" in message_lower:
                return "FreeCell solitaire card game"
            return "Klondike Solitaire card game"

        if "blackjack" in message_lower:
            return "Blackjack card game"

        if "chess" in message_lower:
            return "Chess game board"

        # Tools
        if "calculator" in message_lower:
            return "Calculator interface"

        if "timer" in message_lower or "stopwatch" in message_lower:
            return "Timer/stopwatch interface"

        # Data
        if "chart" in message_lower or "graph" in message_lower:
            return "Data chart visualization"

        if "table" in message_lower:
            return "Data table"

        # Default: use the message as-is
        return message

    def _format_memories(self, memories) -> str:
        """Format memories into context string."""
        if not memories:
            return "No relevant memories."

        lines = ["Relevant memories:"]
        for mem in memories[:5]:
            lines.append(f"- {mem.content}")
        return "\n".join(lines)

    async def _analyze_and_store_facts(self, message: str):
        """Analyze message for facts about the user to remember."""
        fact_indicators = [
            ("i like", "preference"),
            ("i prefer", "preference"),
            ("i love", "preference"),
            ("i hate", "preference"),
            ("i'm a", "background"),
            ("i am a", "background"),
            ("i work", "background"),
            ("i think", "opinion"),
            ("i believe", "opinion"),
            ("i usually", "preference"),
            ("i always", "preference"),
            ("i never", "preference"),
        ]

        message_lower = message.lower()
        for indicator, fact_type in fact_indicators:
            if indicator in message_lower:
                await self.memory_service.store_user_fact(
                    self.memory_ctx,
                    fact=f"User expressed: {message}",
                    fact_type=fact_type,
                )
                logger.info(f"Stored user fact: {fact_type}")
                break

    async def _send_status(self, status: str, message: str):
        """Send status update to frontend."""
        if not self.room:
            return

        try:
            data = json.dumps({
                "type": "agent_status",
                "agent": "voice",
                "status": status,
                "message": message,
            })
            await self.room.local_participant.publish_data(
                payload=data.encode("utf-8"),
                reliable=True,
                topic="agent_communication",
            )
        except Exception as e:
            logger.error(f"Failed to send status: {e}")

    async def on_session_end(self):
        """Called when the session ends."""
        # Reflect on the conversation
        if len(self.conversation_history) > 2:
            reflection = await self.memory_service.reflect(
                self.memory_ctx,
                query="What did I learn about the user from this conversation?",
            )
            if reflection:
                logger.info(f"Session reflection: {reflection}")

        # Clear GUI agent state
        self.gui_agent.clear()
