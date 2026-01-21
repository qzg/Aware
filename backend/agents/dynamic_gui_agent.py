"""Dynamic GUI agent that uses LLM to generate flexible, reactive interfaces.

This agent can create any UI on-the-fly based on conversation context,
from data visualizations to interactive games.

Uses gpt-oss-120b via Cerebras through OpenRouter for fast inference.
"""

import asyncio
import json
import logging
from typing import Any, Optional

from openai import AsyncOpenAI

logger = logging.getLogger(__name__)

# OpenRouter configuration
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openai/gpt-oss-120b"

# Provider preferences to route to Cerebras
CEREBRAS_PROVIDER = {
    "order": ["cerebras"],
    "allow_fallbacks": False,
}

SYSTEM_PROMPT = """You are a GUI generation agent for a voice-first AI interface.
Your job is to create dynamic, interactive user interfaces based on conversation context.

You generate UI by outputting a JSON specification that the frontend will render.
You can create ANYTHING - dashboards, games, forms, visualizations, interactive apps.

## Component System

You output a JSON object with this structure:
{
  "layout": "stack" | "grid" | "columns" | "rows" | "absolute",
  "theme": { "primary": "#color", "background": "#color", ... },
  "components": [ ... ],
  "state": { "key": "initial_value", ... },
  "handlers": { "eventName": "action description", ... }
}

## Available Component Types

### Basic
- text: { type: "text", content: "...", variant: "title|body|caption", style: {...} }
- button: { type: "button", label: "...", action: "handler_name", variant: "primary|secondary" }
- input: { type: "input", inputType: "text|number|select", label: "...", bind: "state_key", options: [...] }
- image: { type: "image", src: "url_or_emoji", alt: "...", size: "sm|md|lg|xl" }

### Layout
- card: { type: "card", title: "...", children: [...], variant: "default|elevated|outlined" }
- container: { type: "container", layout: "...", children: [...], style: {...} }
- grid: { type: "grid", columns: 3, gap: 4, children: [...] }
- spacer: { type: "spacer", size: "sm|md|lg" }

### Data Display
- chart: { type: "chart", chartType: "line|bar|pie", data: {...}, title: "..." }
- table: { type: "table", columns: [...], rows: [...] }
- list: { type: "list", items: [...], variant: "default|cards" }
- stat: { type: "stat", label: "...", value: "...", change: "...", trend: "up|down" }

### Interactive
- clickable: { type: "clickable", action: "handler_name", children: [...] }
- draggable: { type: "draggable", id: "...", group: "...", children: [...] }
- dropzone: { type: "dropzone", id: "...", accepts: ["group"], children: [...] }

### Game Elements
- playingCard: { type: "playingCard", suit: "hearts|diamonds|clubs|spades", rank: "A|2-10|J|Q|K", faceUp: true }
- cardStack: { type: "cardStack", cards: [...], spread: "none|horizontal|vertical|fan", clickable: true }
- gameBoard: { type: "gameBoard", layout: {...}, zones: [...] }

### Special
- canvas: { type: "canvas", width: 400, height: 300, draw: [...] }
- timer: { type: "timer", duration: 60, autoStart: false, bind: "state_key" }
- counter: { type: "counter", bind: "state_key", min: 0, max: 100 }

## State Management

Define initial state:
"state": {
  "score": 0,
  "cards": [...],
  "gameStarted": false
}

Components can bind to state with "bind": "state_key"
Handlers modify state through actions.

## Event Handlers

Define handlers that describe what should happen:
"handlers": {
  "onCardClick": "Move the clicked card to the appropriate pile following solitaire rules",
  "onNewGame": "Shuffle and deal a new game of solitaire",
  "onDraw": "Draw cards from the deck to the waste pile"
}

The frontend interprets these and calls back to update state.

## Style Properties

Components can include style objects:
"style": {
  "backgroundColor": "#color",
  "padding": 16,
  "borderRadius": 8,
  "width": "100%" | 200,
  "height": "auto" | 300,
  "display": "flex",
  "gap": 8
}

## Examples

### Simple Counter App
{
  "layout": "stack",
  "state": { "count": 0 },
  "components": [
    { "type": "text", "content": "Counter", "variant": "title" },
    { "type": "text", "content": "{count}", "variant": "body", "bind": "count" },
    { "type": "container", "layout": "row", "children": [
      { "type": "button", "label": "-", "action": "decrement" },
      { "type": "button", "label": "+", "action": "increment" }
    ]}
  ],
  "handlers": {
    "increment": "Add 1 to count",
    "decrement": "Subtract 1 from count"
  }
}

### Playing Card Display
{
  "type": "playingCard",
  "suit": "hearts",
  "rank": "A",
  "faceUp": true
}

When generating UI:
1. Think about what the user needs to SEE and INTERACT with
2. Create a complete, functional interface
3. Include all necessary state for interactivity
4. Make it visually appealing with proper layout and spacing
5. For games, include complete game logic in the state and handlers
"""


class DynamicGUIAgent:
    """Agent that dynamically generates UI using LLM.

    Uses gpt-oss-120b via Cerebras through OpenRouter for extremely fast
    inference (3000+ tokens/sec), enabling real-time UI generation.
    """

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_MODEL,
        room=None,
        use_openrouter: bool = True,
    ):
        """Initialize the dynamic GUI agent.

        Args:
            api_key: API key (OpenRouter key if use_openrouter=True, else OpenAI key)
            model: Model to use (default: openai/gpt-oss-120b via OpenRouter)
            room: LiveKit room for sending UI updates
            use_openrouter: If True, use OpenRouter with Cerebras provider
        """
        self.use_openrouter = use_openrouter

        if use_openrouter:
            self.client = AsyncOpenAI(
                api_key=api_key,
                base_url=OPENROUTER_BASE_URL,
            )
        else:
            self.client = AsyncOpenAI(api_key=api_key)

        self.model = model
        self.room = room
        self.current_state: dict[str, Any] = {}
        self.current_spec: Optional[dict] = None
        self.conversation_context: list[dict] = []

    async def generate_ui(
        self,
        user_request: str,
        context: Optional[str] = None,
        current_state: Optional[dict] = None,
    ) -> dict:
        """
        Generate a UI specification based on user request.

        Args:
            user_request: What the user wants (e.g., "Let's play solitaire")
            context: Additional context from the conversation
            current_state: Current UI state if updating existing UI

        Returns:
            UI specification dict
        """
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
        ]

        # Add conversation context
        for msg in self.conversation_context[-5:]:  # Last 5 messages
            messages.append(msg)

        # Build the user message
        user_message = f"User request: {user_request}"
        if context:
            user_message += f"\n\nConversation context: {context}"
        if current_state:
            user_message += f"\n\nCurrent state: {json.dumps(current_state)}"

        user_message += "\n\nGenerate a complete UI specification as JSON."

        messages.append({"role": "user", "content": user_message})

        try:
            # Build request kwargs
            request_kwargs = {
                "model": self.model,
                "messages": messages,
                "response_format": {"type": "json_object"},
                "temperature": 0.7,
            }

            # Add Cerebras provider preference for OpenRouter
            if self.use_openrouter:
                request_kwargs["extra_body"] = {"provider": CEREBRAS_PROVIDER}

            response = await self.client.chat.completions.create(**request_kwargs)

            spec_text = response.choices[0].message.content
            spec = json.loads(spec_text)

            # Store for context
            self.conversation_context.append({"role": "user", "content": user_request})
            self.conversation_context.append({"role": "assistant", "content": spec_text})

            self.current_spec = spec
            if "state" in spec:
                self.current_state = spec["state"]

            logger.info(f"Generated UI with {len(spec.get('components', []))} components")
            return spec

        except Exception as e:
            logger.error(f"Failed to generate UI: {e}")
            return self._error_ui(str(e))

    async def handle_action(
        self,
        action_name: str,
        action_data: Optional[dict] = None,
    ) -> dict:
        """
        Handle a user action and update the UI accordingly.

        Args:
            action_name: Name of the action/handler
            action_data: Additional data (e.g., which card was clicked)

        Returns:
            Updated UI specification
        """
        if not self.current_spec:
            return self._error_ui("No active UI")

        handlers = self.current_spec.get("handlers", {})
        handler_description = handlers.get(action_name, f"Handle {action_name}")

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"""The user triggered action: {action_name}
Action data: {json.dumps(action_data) if action_data else 'None'}

Handler description: {handler_description}

Current UI state: {json.dumps(self.current_state)}

Current UI spec: {json.dumps(self.current_spec)}

Update the UI state and components as needed based on this action.
Return the complete updated UI specification."""
            }
        ]

        try:
            # Build request kwargs
            request_kwargs = {
                "model": self.model,
                "messages": messages,
                "response_format": {"type": "json_object"},
                "temperature": 0.3,  # Lower temp for more consistent game logic
            }

            # Add Cerebras provider preference for OpenRouter
            if self.use_openrouter:
                request_kwargs["extra_body"] = {"provider": CEREBRAS_PROVIDER}

            response = await self.client.chat.completions.create(**request_kwargs)

            spec = json.loads(response.choices[0].message.content)
            self.current_spec = spec
            if "state" in spec:
                self.current_state = spec["state"]

            return spec

        except Exception as e:
            logger.error(f"Failed to handle action: {e}")
            return self.current_spec or self._error_ui(str(e))

    async def refine_ui(self, feedback: str) -> dict:
        """
        Refine the current UI based on user feedback.

        Args:
            feedback: User's feedback or request for changes

        Returns:
            Updated UI specification
        """
        if not self.current_spec:
            return await self.generate_ui(feedback)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"""Current UI: {json.dumps(self.current_spec)}

User feedback: {feedback}

Update the UI based on this feedback. Return the complete updated specification."""
            }
        ]

        try:
            # Build request kwargs
            request_kwargs = {
                "model": self.model,
                "messages": messages,
                "response_format": {"type": "json_object"},
                "temperature": 0.7,
            }

            # Add Cerebras provider preference for OpenRouter
            if self.use_openrouter:
                request_kwargs["extra_body"] = {"provider": CEREBRAS_PROVIDER}

            response = await self.client.chat.completions.create(**request_kwargs)

            spec = json.loads(response.choices[0].message.content)
            self.current_spec = spec
            if "state" in spec:
                self.current_state = spec["state"]

            return spec

        except Exception as e:
            logger.error(f"Failed to refine UI: {e}")
            return self.current_spec or self._error_ui(str(e))

    async def send_to_frontend(self, spec: dict):
        """Send the UI specification to the frontend via data channel."""
        if not self.room:
            logger.warning("No room connected, cannot send UI")
            return

        try:
            message = json.dumps({
                "type": "dynamic_ui",
                "spec": spec,
            })

            await self.room.local_participant.publish_data(
                payload=message.encode("utf-8"),
                reliable=True,
                topic="gui_update",
            )
            logger.debug("Sent dynamic UI to frontend")

        except Exception as e:
            logger.error(f"Failed to send UI: {e}")

    def _error_ui(self, error: str) -> dict:
        """Generate an error UI."""
        return {
            "layout": "stack",
            "components": [
                {
                    "type": "card",
                    "variant": "outlined",
                    "children": [
                        {"type": "text", "content": "Error", "variant": "title"},
                        {"type": "text", "content": error, "variant": "body"},
                    ]
                }
            ]
        }

    def clear(self):
        """Clear the current UI state."""
        self.current_spec = None
        self.current_state = {}
        self.conversation_context = []


# Solitaire-specific helper for demonstration
SOLITAIRE_PROMPT = """Create a fully playable Klondike Solitaire game.

The game should have:
1. A deck area (top left) showing remaining cards
2. A waste pile (next to deck) showing drawn cards
3. Four foundation piles (top right) for building up suits A-K
4. Seven tableau columns with cards dealt in the classic pyramid pattern

Include:
- All 52 cards properly distributed
- Face-down cards in tableau (shown as card backs)
- Top cards face-up and clickable
- Proper game state tracking
- Handlers for: drawing cards, moving cards, auto-complete

Make it visually appealing with proper spacing and a green felt background."""


async def generate_solitaire_game(agent: DynamicGUIAgent) -> dict:
    """Helper to generate a complete solitaire game."""
    return await agent.generate_ui(
        user_request="I want to play solitaire",
        context=SOLITAIRE_PROMPT,
    )
