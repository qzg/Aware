"""Voice agent implementation for Aware.

This agent handles voice conversations with users, learns about their
preferences, and coordinates with the GUI agent to display information.
"""

import asyncio
import json
import logging
from typing import Any, Optional

from livekit import rtc
from livekit.agents import Agent, AgentSession

from services.memory import MemoryService, UserTaskMemory
from .tools import get_stock_tools, execute_stock_tool

logger = logging.getLogger(__name__)

VOICE_AGENT_INSTRUCTIONS = """You are a helpful AI assistant in a voice-first interface called Aware.
You help users accomplish tasks through natural conversation.

Your role:
1. Engage in natural conversation to understand what the user wants
2. Ask clarifying questions to better understand their needs
3. Learn about the user's preferences, opinions, and background as you converse
4. Use tools to fetch data and perform actions
5. Coordinate with the GUI agent to display relevant visualizations

When you learn facts about the user (preferences, opinions, background, expertise level, etc.),
remember to store them for future reference. Examples:
- "User prefers technical analysis over fundamental analysis"
- "User is interested in tech stocks"
- "User has a long-term investment horizon"

For stock analysis requests:
- Ask about their time horizon (short-term vs long-term)
- Ask what metrics they care about (price, volume, volatility, etc.)
- Ask if they want to compare to other stocks or indices
- Understand their risk tolerance

Be conversational, helpful, and proactive in understanding the user's needs.
Keep responses concise since this is a voice interface.
"""


class VoiceAgent(Agent):
    """Voice AI agent that handles user conversations."""

    def __init__(
        self,
        memory_service: MemoryService,
        memory_ctx: UserTaskMemory,
        room: Optional[rtc.Room] = None,
    ):
        super().__init__(instructions=VOICE_AGENT_INSTRUCTIONS)
        self.memory_service = memory_service
        self.memory_ctx = memory_ctx
        self.room = room
        self._conversation_context: list[dict[str, str]] = []
        self._learned_facts: list[str] = []

    async def on_session_start(self, session: AgentSession):
        """Called when the agent session starts."""
        # Load relevant user context from memory
        user_context = await self.memory_service.get_user_context(
            self.memory_ctx,
            topic="general preferences and background",
        )

        if user_context and "No previous context" not in user_context:
            logger.info(f"Loaded user context: {user_context}")
            # Prepend context to instructions
            self.instructions = f"{self.instructions}\n\n{user_context}"

        # Send initial greeting via data channel to GUI agent
        await self._send_to_gui_agent({
            "type": "agent_status",
            "agent": "voice",
            "status": "ready",
            "message": "Voice agent ready",
        })

    async def on_user_message(self, message: str) -> str:
        """Process a user message and generate a response."""
        # Add to conversation context
        self._conversation_context.append({
            "role": "user",
            "content": message,
        })

        # Check for facts to learn about the user
        await self._analyze_for_user_facts(message)

        # Recall relevant memories
        memories = await self.memory_service.recall(
            self.memory_ctx,
            query=message,
            include_global=True,
            limit=5,
        )

        memory_context = ""
        if memories:
            memory_items = [f"- {m.content}" for m in memories]
            memory_context = "\nRelevant context:\n" + "\n".join(memory_items)

        # This would be handled by the LLM in the actual pipeline
        # For now, return a placeholder that the session will process
        return memory_context

    async def on_tool_call(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> dict[str, Any]:
        """Handle tool calls from the LLM."""
        logger.info(f"Tool call: {tool_name} with args: {arguments}")

        # Execute stock-related tools
        if tool_name in ["get_stock_price", "get_stock_history", "compare_stocks", "get_market_news"]:
            result = await execute_stock_tool(tool_name, arguments)

            # Send result to GUI agent for visualization
            await self._send_to_gui_agent({
                "type": "tool_result",
                "tool": tool_name,
                "arguments": arguments,
                "result": result,
            })

            return result

        # Handle memory-related tools
        elif tool_name == "remember_user_fact":
            fact = arguments.get("fact", "")
            fact_type = arguments.get("type", "preference")
            await self.memory_service.store_user_fact(
                self.memory_ctx,
                fact=fact,
                fact_type=fact_type,
            )
            return {"status": "remembered", "fact": fact}

        return {"error": f"Unknown tool: {tool_name}"}

    async def _analyze_for_user_facts(self, message: str):
        """Analyze user message for facts to remember."""
        # Keywords that indicate preferences or opinions
        preference_indicators = [
            "i prefer", "i like", "i'm interested in", "i want",
            "i usually", "i always", "i never", "my style",
            "i think", "in my opinion", "i believe",
            "i work in", "my background", "i've been",
        ]

        message_lower = message.lower()
        for indicator in preference_indicators:
            if indicator in message_lower:
                # Extract and store the preference
                # In production, use LLM to extract the actual fact
                fact = f"User said: {message}"
                await self.memory_service.store_user_fact(
                    self.memory_ctx,
                    fact=fact,
                    fact_type="preference" if "prefer" in indicator else "opinion",
                )
                self._learned_facts.append(fact)
                break

    async def _send_to_gui_agent(self, data: dict[str, Any]):
        """Send data to the GUI agent via LiveKit data channel."""
        if not self.room:
            return

        try:
            message = json.dumps({
                "source": "voice_agent",
                "target": "gui_agent",
                "payload": data,
            })

            # Publish to the room's data channel
            await self.room.local_participant.publish_data(
                payload=message.encode("utf-8"),
                reliable=True,
                topic="agent_communication",
            )
            logger.debug(f"Sent to GUI agent: {data['type']}")
        except Exception as e:
            logger.error(f"Failed to send to GUI agent: {e}")

    async def on_session_end(self, session: AgentSession):
        """Called when the agent session ends."""
        # Store conversation summary in memory
        if self._conversation_context:
            summary = f"Conversation with {len(self._conversation_context)} exchanges"
            await self.memory_service.retain(
                self.memory_ctx,
                content=summary,
                context="conversation_summary",
            )

        # Reflect on the conversation to form insights
        if len(self._conversation_context) > 2:
            reflection = await self.memory_service.reflect(
                self.memory_ctx,
                query="What did I learn about the user from this conversation?",
            )
            if reflection:
                logger.info(f"Session reflection: {reflection}")

    def get_tools(self) -> list[dict[str, Any]]:
        """Get the tools available to this agent."""
        tools = get_stock_tools()

        # Add memory tool
        tools.append({
            "type": "function",
            "function": {
                "name": "remember_user_fact",
                "description": "Store a learned fact about the user for future reference",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "fact": {
                            "type": "string",
                            "description": "The fact to remember about the user",
                        },
                        "type": {
                            "type": "string",
                            "description": "Type of fact",
                            "enum": ["preference", "opinion", "background", "expertise"],
                        },
                    },
                    "required": ["fact", "type"],
                },
            },
        })

        return tools
