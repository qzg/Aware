"""Tests for agent tools."""

import sys
from unittest.mock import MagicMock

# Mock livekit before any imports
sys.modules['livekit'] = MagicMock()
sys.modules['livekit.rtc'] = MagicMock()
sys.modules['livekit.api'] = MagicMock()
sys.modules['livekit.agents'] = MagicMock()

import pytest
from datetime import datetime

from agents.tools import (
    get_stock_tools,
    get_gui_tools,
    execute_stock_tool,
)


class TestStockTools:
    """Tests for stock-related tools."""

    def test_get_stock_tools_returns_list(self):
        """Test that get_stock_tools returns a list of tools."""
        tools = get_stock_tools()
        assert isinstance(tools, list)
        assert len(tools) > 0

    def test_stock_tools_have_required_fields(self):
        """Test that all stock tools have required fields."""
        tools = get_stock_tools()

        for tool in tools:
            assert "type" in tool
            assert tool["type"] == "function"
            assert "function" in tool
            assert "name" in tool["function"]
            assert "description" in tool["function"]
            assert "parameters" in tool["function"]

    def test_stock_tools_names(self):
        """Test expected stock tool names."""
        tools = get_stock_tools()
        tool_names = [t["function"]["name"] for t in tools]

        assert "get_stock_price" in tool_names
        assert "get_stock_history" in tool_names
        assert "compare_stocks" in tool_names
        assert "get_market_news" in tool_names

    def test_get_stock_price_parameters(self):
        """Test get_stock_price tool parameters."""
        tools = get_stock_tools()
        price_tool = next(
            t for t in tools if t["function"]["name"] == "get_stock_price"
        )

        params = price_tool["function"]["parameters"]
        assert "ticker" in params["properties"]
        assert "ticker" in params["required"]

    def test_get_stock_history_parameters(self):
        """Test get_stock_history tool parameters."""
        tools = get_stock_tools()
        history_tool = next(
            t for t in tools if t["function"]["name"] == "get_stock_history"
        )

        params = history_tool["function"]["parameters"]
        assert "ticker" in params["properties"]
        assert "period" in params["properties"]
        assert "enum" in params["properties"]["period"]

    def test_compare_stocks_parameters(self):
        """Test compare_stocks tool parameters."""
        tools = get_stock_tools()
        compare_tool = next(
            t for t in tools if t["function"]["name"] == "compare_stocks"
        )

        params = compare_tool["function"]["parameters"]
        assert "tickers" in params["properties"]
        assert params["properties"]["tickers"]["type"] == "array"


class TestGUITools:
    """Tests for GUI-related tools."""

    def test_get_gui_tools_returns_list(self):
        """Test that get_gui_tools returns a list of tools."""
        tools = get_gui_tools()
        assert isinstance(tools, list)
        assert len(tools) > 0

    def test_gui_tools_have_required_fields(self):
        """Test that all GUI tools have required fields."""
        tools = get_gui_tools()

        for tool in tools:
            assert "type" in tool
            assert tool["type"] == "function"
            assert "function" in tool
            assert "name" in tool["function"]

    def test_gui_tools_names(self):
        """Test expected GUI tool names."""
        tools = get_gui_tools()
        tool_names = [t["function"]["name"] for t in tools]

        assert "update_gui" in tool_names
        assert "show_chart" in tool_names
        assert "show_table" in tool_names
        assert "request_user_input" in tool_names

    def test_update_gui_component_types(self):
        """Test that update_gui supports expected component types."""
        tools = get_gui_tools()
        update_tool = next(
            t for t in tools if t["function"]["name"] == "update_gui"
        )

        params = update_tool["function"]["parameters"]
        component_props = params["properties"]["components"]["items"]["properties"]
        component_types = component_props["type"]["enum"]

        expected_types = ["text", "card", "chart", "table", "input", "button"]
        for expected in expected_types:
            assert expected in component_types


class TestStockToolExecution:
    """Tests for stock tool execution."""

    @pytest.mark.asyncio
    async def test_get_stock_price_known_ticker(self):
        """Test getting price for a known ticker."""
        result = await execute_stock_tool(
            "get_stock_price",
            {"ticker": "IBM"},
        )

        assert "ticker" in result
        assert result["ticker"] == "IBM"
        assert "price" in result
        assert "change" in result
        assert "change_percent" in result
        assert "timestamp" in result

    @pytest.mark.asyncio
    async def test_get_stock_price_unknown_ticker(self):
        """Test getting price for unknown ticker (uses mock data)."""
        result = await execute_stock_tool(
            "get_stock_price",
            {"ticker": "UNKNOWN123"},
        )

        assert "ticker" in result
        assert "price" in result
        assert isinstance(result["price"], (int, float))

    @pytest.mark.asyncio
    async def test_get_stock_price_case_insensitive(self):
        """Test that ticker lookup is case-insensitive."""
        result = await execute_stock_tool(
            "get_stock_price",
            {"ticker": "ibm"},
        )

        assert result["ticker"] == "IBM"

    @pytest.mark.asyncio
    async def test_get_stock_history(self):
        """Test getting stock history."""
        result = await execute_stock_tool(
            "get_stock_history",
            {"ticker": "AAPL", "period": "1mo"},
        )

        assert "ticker" in result
        assert result["ticker"] == "AAPL"
        assert "period" in result
        assert result["period"] == "1mo"
        assert "data" in result
        assert isinstance(result["data"], list)
        assert len(result["data"]) > 0

        # Check data structure
        first_item = result["data"][0]
        assert "date" in first_item
        assert "open" in first_item
        assert "high" in first_item
        assert "low" in first_item
        assert "close" in first_item
        assert "volume" in first_item

    @pytest.mark.asyncio
    async def test_get_stock_history_default_period(self):
        """Test stock history with default period."""
        result = await execute_stock_tool(
            "get_stock_history",
            {"ticker": "MSFT"},
        )

        assert result["period"] == "1mo"

    @pytest.mark.asyncio
    async def test_get_stock_history_different_periods(self):
        """Test stock history with different periods."""
        periods = ["1d", "5d", "1mo", "3mo", "6mo", "1y"]

        for period in periods:
            result = await execute_stock_tool(
                "get_stock_history",
                {"ticker": "GOOGL", "period": period},
            )
            assert result["period"] == period

    @pytest.mark.asyncio
    async def test_compare_stocks(self):
        """Test comparing multiple stocks."""
        result = await execute_stock_tool(
            "compare_stocks",
            {"tickers": ["IBM", "AAPL", "GOOGL"], "period": "3mo"},
        )

        assert "period" in result
        assert result["period"] == "3mo"
        assert "comparison" in result

        comparison = result["comparison"]
        assert "IBM" in comparison
        assert "AAPL" in comparison
        assert "GOOGL" in comparison

        for ticker in ["IBM", "AAPL", "GOOGL"]:
            assert "start_price" in comparison[ticker]
            assert "end_price" in comparison[ticker]
            assert "change_percent" in comparison[ticker]

    @pytest.mark.asyncio
    async def test_compare_stocks_default_period(self):
        """Test stock comparison with default period."""
        result = await execute_stock_tool(
            "compare_stocks",
            {"tickers": ["IBM", "MSFT"]},
        )

        assert result["period"] == "1mo"

    @pytest.mark.asyncio
    async def test_get_market_news(self):
        """Test getting market news."""
        result = await execute_stock_tool(
            "get_market_news",
            {"topic": "IBM"},
        )

        assert "topic" in result
        assert result["topic"] == "IBM"
        assert "articles" in result
        assert isinstance(result["articles"], list)
        assert len(result["articles"]) > 0

        first_article = result["articles"][0]
        assert "title" in first_article
        assert "summary" in first_article
        assert "source" in first_article
        assert "date" in first_article

    @pytest.mark.asyncio
    async def test_unknown_tool(self):
        """Test executing unknown tool."""
        result = await execute_stock_tool(
            "nonexistent_tool",
            {},
        )

        assert "error" in result
        assert "Unknown tool" in result["error"]

    @pytest.mark.asyncio
    async def test_tool_with_missing_args(self):
        """Test tool execution with missing arguments."""
        # This should raise KeyError which gets caught
        result = await execute_stock_tool(
            "get_stock_price",
            {},  # Missing 'ticker'
        )

        assert "error" in result


class TestToolConsistency:
    """Tests for tool consistency and data quality."""

    @pytest.mark.asyncio
    async def test_stock_price_timestamp_format(self):
        """Test that timestamp is in ISO format."""
        result = await execute_stock_tool(
            "get_stock_price",
            {"ticker": "IBM"},
        )

        timestamp = result["timestamp"]
        # Should be parseable as ISO format
        datetime.fromisoformat(timestamp)

    @pytest.mark.asyncio
    async def test_stock_history_dates_sorted(self):
        """Test that history dates are sorted chronologically."""
        result = await execute_stock_tool(
            "get_stock_history",
            {"ticker": "IBM", "period": "1mo"},
        )

        dates = [item["date"] for item in result["data"]]
        assert dates == sorted(dates)

    @pytest.mark.asyncio
    async def test_stock_comparison_change_calculation(self):
        """Test that change percent is calculated correctly."""
        result = await execute_stock_tool(
            "compare_stocks",
            {"tickers": ["IBM"], "period": "1mo"},
        )

        ibm = result["comparison"]["IBM"]
        expected_change = ((ibm["end_price"] - ibm["start_price"]) / ibm["start_price"]) * 100

        # Allow small floating point differences
        assert abs(ibm["change_percent"] - expected_change) < 0.01
