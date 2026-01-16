"""Tool definitions for agents."""

import json
import logging
from datetime import datetime, timedelta
from typing import Any

logger = logging.getLogger(__name__)


def get_stock_tools() -> list[dict[str, Any]]:
    """Get tool definitions for stock analysis."""
    return [
        {
            "type": "function",
            "function": {
                "name": "get_stock_price",
                "description": "Get the current stock price for a given ticker symbol",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "ticker": {
                            "type": "string",
                            "description": "The stock ticker symbol (e.g., IBM, AAPL, GOOGL)",
                        },
                    },
                    "required": ["ticker"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "get_stock_history",
                "description": "Get historical stock price data for analysis",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "ticker": {
                            "type": "string",
                            "description": "The stock ticker symbol",
                        },
                        "period": {
                            "type": "string",
                            "description": "Time period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y",
                            "enum": ["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y"],
                        },
                    },
                    "required": ["ticker", "period"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "compare_stocks",
                "description": "Compare multiple stocks over a time period",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "tickers": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of ticker symbols to compare",
                        },
                        "period": {
                            "type": "string",
                            "description": "Time period for comparison",
                            "enum": ["1mo", "3mo", "6mo", "1y"],
                        },
                    },
                    "required": ["tickers", "period"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "get_market_news",
                "description": "Get recent news about a stock or the market",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "topic": {
                            "type": "string",
                            "description": "Stock ticker or market topic to get news about",
                        },
                    },
                    "required": ["topic"],
                },
            },
        },
    ]


def get_gui_tools() -> list[dict[str, Any]]:
    """Get tool definitions for GUI generation."""
    return [
        {
            "type": "function",
            "function": {
                "name": "update_gui",
                "description": "Update the user's GUI with new components",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "components": {
                            "type": "array",
                            "description": "List of GUI components to render",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "type": {
                                        "type": "string",
                                        "enum": [
                                            "text",
                                            "card",
                                            "chart",
                                            "table",
                                            "input",
                                            "button",
                                            "select",
                                            "progress",
                                            "alert",
                                            "list",
                                        ],
                                    },
                                    "id": {"type": "string"},
                                    "props": {"type": "object"},
                                },
                                "required": ["type", "id"],
                            },
                        },
                        "layout": {
                            "type": "string",
                            "description": "Layout style for components",
                            "enum": ["stack", "grid", "split"],
                        },
                    },
                    "required": ["components"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "show_chart",
                "description": "Display a chart to the user",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "chart_type": {
                            "type": "string",
                            "enum": ["line", "bar", "pie", "candlestick", "area"],
                        },
                        "title": {"type": "string"},
                        "data": {
                            "type": "object",
                            "description": "Chart data with labels and values",
                        },
                    },
                    "required": ["chart_type", "title", "data"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "show_table",
                "description": "Display tabular data to the user",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "columns": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "rows": {
                            "type": "array",
                            "items": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                        },
                    },
                    "required": ["columns", "rows"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "request_user_input",
                "description": "Ask the user for input via the GUI",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "input_type": {
                            "type": "string",
                            "enum": ["text", "select", "multiselect", "date", "number"],
                        },
                        "label": {"type": "string"},
                        "options": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Options for select/multiselect inputs",
                        },
                        "placeholder": {"type": "string"},
                    },
                    "required": ["input_type", "label"],
                },
            },
        },
    ]


async def execute_stock_tool(
    tool_name: str,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    """Execute a stock-related tool and return results."""
    try:
        if tool_name == "get_stock_price":
            return await _get_stock_price(arguments["ticker"])
        elif tool_name == "get_stock_history":
            return await _get_stock_history(
                arguments["ticker"],
                arguments.get("period", "1mo"),
            )
        elif tool_name == "compare_stocks":
            return await _compare_stocks(
                arguments["tickers"],
                arguments.get("period", "1mo"),
            )
        elif tool_name == "get_market_news":
            return await _get_market_news(arguments["topic"])
        else:
            return {"error": f"Unknown tool: {tool_name}"}
    except Exception as e:
        logger.error(f"Tool execution error: {e}")
        return {"error": str(e)}


async def _get_stock_price(ticker: str) -> dict[str, Any]:
    """Get current stock price (mock implementation)."""
    # In production, use yfinance or a real API
    mock_prices = {
        "IBM": {"price": 187.42, "change": 2.34, "change_percent": 1.26},
        "AAPL": {"price": 243.85, "change": -1.20, "change_percent": -0.49},
        "GOOGL": {"price": 192.18, "change": 3.45, "change_percent": 1.83},
        "MSFT": {"price": 425.22, "change": 5.67, "change_percent": 1.35},
    }
    ticker = ticker.upper()
    if ticker in mock_prices:
        data = mock_prices[ticker]
        return {
            "ticker": ticker,
            "price": data["price"],
            "change": data["change"],
            "change_percent": data["change_percent"],
            "timestamp": datetime.utcnow().isoformat(),
        }
    return {
        "ticker": ticker,
        "price": 100.00 + hash(ticker) % 200,
        "change": (hash(ticker) % 10) - 5,
        "change_percent": ((hash(ticker) % 10) - 5) / 100,
        "timestamp": datetime.utcnow().isoformat(),
    }


async def _get_stock_history(ticker: str, period: str) -> dict[str, Any]:
    """Get historical stock data (mock implementation)."""
    # Generate mock historical data
    periods_map = {
        "1d": 1,
        "5d": 5,
        "1mo": 30,
        "3mo": 90,
        "6mo": 180,
        "1y": 365,
        "2y": 730,
        "5y": 1825,
    }
    days = periods_map.get(period, 30)

    base_price = 100.0 + hash(ticker.upper()) % 200
    history = []
    for i in range(min(days, 100)):  # Limit to 100 data points
        date = datetime.utcnow() - timedelta(days=days - i)
        # Simple random walk
        variation = ((hash(f"{ticker}{i}") % 100) - 50) / 10
        price = base_price + variation
        history.append({
            "date": date.strftime("%Y-%m-%d"),
            "open": round(price - 1, 2),
            "high": round(price + 2, 2),
            "low": round(price - 2, 2),
            "close": round(price, 2),
            "volume": 1000000 + (hash(f"{ticker}{i}") % 5000000),
        })

    return {
        "ticker": ticker.upper(),
        "period": period,
        "data": history,
    }


async def _compare_stocks(tickers: list[str], period: str) -> dict[str, Any]:
    """Compare multiple stocks (mock implementation)."""
    results = {}
    for ticker in tickers:
        history = await _get_stock_history(ticker, period)
        if history["data"]:
            start_price = history["data"][0]["close"]
            end_price = history["data"][-1]["close"]
            change_percent = ((end_price - start_price) / start_price) * 100
            results[ticker.upper()] = {
                "start_price": start_price,
                "end_price": end_price,
                "change_percent": round(change_percent, 2),
            }
    return {
        "period": period,
        "comparison": results,
    }


async def _get_market_news(topic: str) -> dict[str, Any]:
    """Get market news (mock implementation)."""
    # Mock news data
    mock_news = [
        {
            "title": f"{topic.upper()} Shows Strong Q4 Performance",
            "summary": f"Analysts upgrade {topic.upper()} following better-than-expected earnings.",
            "source": "Financial Times",
            "date": datetime.utcnow().strftime("%Y-%m-%d"),
        },
        {
            "title": f"Market Analysis: {topic.upper()} Sector Outlook",
            "summary": "Industry experts weigh in on the future growth potential.",
            "source": "Bloomberg",
            "date": (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%d"),
        },
        {
            "title": f"Institutional Investors Increase {topic.upper()} Holdings",
            "summary": "Major funds report increased positions in recent SEC filings.",
            "source": "Reuters",
            "date": (datetime.utcnow() - timedelta(days=2)).strftime("%Y-%m-%d"),
        },
    ]
    return {
        "topic": topic,
        "articles": mock_news,
    }
