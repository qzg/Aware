"""GUI agent implementation for Aware.

This agent generates dynamic UI components based on conversation context
and tool results from the voice agent.
"""

import asyncio
import json
import logging
from dataclasses import dataclass, field
from typing import Any, Optional

from livekit import rtc

logger = logging.getLogger(__name__)

GUI_AGENT_INSTRUCTIONS = """You are a GUI generation agent for the Aware voice-first interface.
Your role is to create appropriate visual components based on conversation context.

When receiving tool results from the voice agent, generate appropriate UI components:
- Stock prices → Show a card with price, change, and trend indicator
- Stock history → Show a line chart with the historical data
- Stock comparisons → Show a bar chart or table comparing metrics
- Market news → Show a list of news cards

Available component types:
- text: Display text content
- card: Info card with title, value, and optional trend
- chart: Line, bar, pie, candlestick, or area charts
- table: Tabular data display
- input: Request user input
- button: Action button
- select: Dropdown selection
- progress: Loading/progress indicator
- alert: Warning or info message
- list: Bulleted or numbered list

Keep the UI clean and focused on the current conversation topic.
Update incrementally rather than replacing everything.
"""


@dataclass
class GUIComponent:
    """Represents a GUI component to render."""
    type: str
    id: str
    props: dict[str, Any] = field(default_factory=dict)


@dataclass
class GUIState:
    """Current state of the GUI."""
    components: list[GUIComponent] = field(default_factory=list)
    layout: str = "stack"
    theme: str = "light"


class GUIAgent:
    """Agent that generates dynamic UI based on conversation context."""

    def __init__(self, room: Optional[rtc.Room] = None):
        self.room = room
        self.state = GUIState()
        self._component_counter = 0

    def _next_id(self, prefix: str = "comp") -> str:
        """Generate a unique component ID."""
        self._component_counter += 1
        return f"{prefix}-{self._component_counter}"

    async def on_data_received(self, data: dict[str, Any]):
        """Handle data received from voice agent."""
        payload = data.get("payload", {})
        msg_type = payload.get("type")

        if msg_type == "tool_result":
            await self._handle_tool_result(payload)
        elif msg_type == "agent_status":
            await self._handle_agent_status(payload)
        elif msg_type == "conversation_update":
            await self._handle_conversation_update(payload)

    async def _handle_tool_result(self, payload: dict[str, Any]):
        """Generate UI components based on tool results."""
        tool = payload.get("tool")
        result = payload.get("result", {})
        arguments = payload.get("arguments", {})

        if "error" in result:
            await self._add_error_component(result["error"])
            return

        if tool == "get_stock_price":
            await self._render_stock_price(result)
        elif tool == "get_stock_history":
            await self._render_stock_history(result)
        elif tool == "compare_stocks":
            await self._render_stock_comparison(result)
        elif tool == "get_market_news":
            await self._render_news(result)

    async def _handle_agent_status(self, payload: dict[str, Any]):
        """Handle agent status updates."""
        status = payload.get("status")
        message = payload.get("message", "")

        if status == "ready":
            # Clear previous state and show welcome
            self.state.components = [
                GUIComponent(
                    type="card",
                    id=self._next_id("welcome"),
                    props={
                        "title": "Aware",
                        "subtitle": "Voice-First AI Interface",
                        "content": "Say something to get started. Try: 'Analyze IBM stock trends'",
                        "variant": "hero",
                    },
                ),
            ]
            await self._send_gui_update()

    async def _handle_conversation_update(self, payload: dict[str, Any]):
        """Handle conversation state changes."""
        topic = payload.get("topic")
        if topic:
            # Add a topic indicator
            self.state.components.insert(0, GUIComponent(
                type="text",
                id=self._next_id("topic"),
                props={
                    "content": f"Topic: {topic}",
                    "variant": "subtitle",
                },
            ))
            await self._send_gui_update()

    async def _render_stock_price(self, data: dict[str, Any]):
        """Render stock price card."""
        ticker = data.get("ticker", "???")
        price = data.get("price", 0)
        change = data.get("change", 0)
        change_percent = data.get("change_percent", 0)

        trend = "up" if change > 0 else "down" if change < 0 else "neutral"

        component = GUIComponent(
            type="card",
            id=self._next_id("stock"),
            props={
                "title": ticker,
                "value": f"${price:.2f}",
                "change": f"{'+' if change > 0 else ''}{change:.2f} ({change_percent:.2f}%)",
                "trend": trend,
                "variant": "metric",
            },
        )

        self.state.components.append(component)
        await self._send_gui_update()

    async def _render_stock_history(self, data: dict[str, Any]):
        """Render stock history chart."""
        ticker = data.get("ticker", "???")
        period = data.get("period", "1mo")
        history = data.get("data", [])

        # Prepare chart data
        labels = [item["date"] for item in history]
        values = [item["close"] for item in history]

        component = GUIComponent(
            type="chart",
            id=self._next_id("chart"),
            props={
                "chartType": "line",
                "title": f"{ticker} - {period} History",
                "data": {
                    "labels": labels,
                    "datasets": [{
                        "label": "Close Price",
                        "data": values,
                        "borderColor": "#3b82f6",
                        "fill": True,
                        "backgroundColor": "rgba(59, 130, 246, 0.1)",
                    }],
                },
                "options": {
                    "responsive": True,
                    "maintainAspectRatio": False,
                },
            },
        )

        self.state.components.append(component)
        await self._send_gui_update()

    async def _render_stock_comparison(self, data: dict[str, Any]):
        """Render stock comparison chart and table."""
        period = data.get("period", "1mo")
        comparison = data.get("comparison", {})

        # Bar chart for comparison
        tickers = list(comparison.keys())
        changes = [comparison[t]["change_percent"] for t in tickers]

        chart_component = GUIComponent(
            type="chart",
            id=self._next_id("comparison-chart"),
            props={
                "chartType": "bar",
                "title": f"Stock Comparison - {period}",
                "data": {
                    "labels": tickers,
                    "datasets": [{
                        "label": "Change %",
                        "data": changes,
                        "backgroundColor": [
                            "#22c55e" if c > 0 else "#ef4444" for c in changes
                        ],
                    }],
                },
            },
        )

        # Table with details
        table_component = GUIComponent(
            type="table",
            id=self._next_id("comparison-table"),
            props={
                "title": "Comparison Details",
                "columns": ["Ticker", "Start Price", "End Price", "Change %"],
                "rows": [
                    [
                        ticker,
                        f"${comparison[ticker]['start_price']:.2f}",
                        f"${comparison[ticker]['end_price']:.2f}",
                        f"{comparison[ticker]['change_percent']:.2f}%",
                    ]
                    for ticker in tickers
                ],
            },
        )

        self.state.components.extend([chart_component, table_component])
        await self._send_gui_update()

    async def _render_news(self, data: dict[str, Any]):
        """Render news list."""
        topic = data.get("topic", "")
        articles = data.get("articles", [])

        component = GUIComponent(
            type="list",
            id=self._next_id("news"),
            props={
                "title": f"News: {topic}",
                "items": [
                    {
                        "title": article["title"],
                        "subtitle": f"{article['source']} - {article['date']}",
                        "content": article["summary"],
                    }
                    for article in articles
                ],
                "variant": "cards",
            },
        )

        self.state.components.append(component)
        await self._send_gui_update()

    async def _add_error_component(self, error: str):
        """Add an error alert component."""
        component = GUIComponent(
            type="alert",
            id=self._next_id("error"),
            props={
                "variant": "error",
                "title": "Error",
                "message": error,
            },
        )
        self.state.components.append(component)
        await self._send_gui_update()

    async def _send_gui_update(self):
        """Send the current GUI state to the frontend."""
        if not self.room:
            return

        try:
            message = json.dumps({
                "type": "gui_update",
                "state": {
                    "components": [
                        {
                            "type": comp.type,
                            "id": comp.id,
                            "props": comp.props,
                        }
                        for comp in self.state.components
                    ],
                    "layout": self.state.layout,
                    "theme": self.state.theme,
                },
            })

            await self.room.local_participant.publish_data(
                payload=message.encode("utf-8"),
                reliable=True,
                topic="gui_update",
            )
            logger.debug(f"Sent GUI update with {len(self.state.components)} components")
        except Exception as e:
            logger.error(f"Failed to send GUI update: {e}")

    def clear_components(self):
        """Clear all components."""
        self.state.components = []

    def set_layout(self, layout: str):
        """Set the GUI layout."""
        self.state.layout = layout

    def set_theme(self, theme: str):
        """Set the GUI theme."""
        self.state.theme = theme

    async def request_input(
        self,
        input_type: str,
        label: str,
        options: Optional[list[str]] = None,
        placeholder: str = "",
    ):
        """Add an input component to request user input via GUI."""
        component = GUIComponent(
            type="input",
            id=self._next_id("input"),
            props={
                "inputType": input_type,
                "label": label,
                "options": options or [],
                "placeholder": placeholder,
            },
        )
        self.state.components.append(component)
        await self._send_gui_update()

    async def show_progress(self, message: str = "Loading..."):
        """Show a progress indicator."""
        component = GUIComponent(
            type="progress",
            id=self._next_id("progress"),
            props={
                "message": message,
                "indeterminate": True,
            },
        )
        self.state.components.append(component)
        await self._send_gui_update()

    async def hide_progress(self):
        """Remove progress indicators."""
        self.state.components = [
            c for c in self.state.components if c.type != "progress"
        ]
        await self._send_gui_update()
