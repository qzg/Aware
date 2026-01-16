"""Tests for the Hindsight memory service integration."""

import sys
from unittest.mock import MagicMock

# Mock livekit before any imports
sys.modules['livekit'] = MagicMock()
sys.modules['livekit.rtc'] = MagicMock()
sys.modules['livekit.api'] = MagicMock()

import pytest
import respx
from httpx import Response

# Now we can import our modules
from services.memory import MemoryService, UserTaskMemory, Memory


class TestUserTaskMemory:
    """Tests for UserTaskMemory dataclass."""

    def test_bank_id_format(self):
        """Test that bank_id follows the expected pattern."""
        memory_ctx = UserTaskMemory(user_id="user123", task_id="task456")
        assert memory_ctx.bank_id == "user:user123:task:task456"

    def test_global_bank_id_format(self):
        """Test that global_bank_id follows the expected pattern."""
        memory_ctx = UserTaskMemory(user_id="user123", task_id="task456")
        assert memory_ctx.global_bank_id == "user:user123:global"

    def test_different_users_have_different_banks(self):
        """Test memory isolation between users."""
        ctx1 = UserTaskMemory(user_id="alice", task_id="task1")
        ctx2 = UserTaskMemory(user_id="bob", task_id="task1")
        assert ctx1.bank_id != ctx2.bank_id
        assert ctx1.global_bank_id != ctx2.global_bank_id

    def test_different_tasks_have_different_banks(self):
        """Test memory isolation between tasks."""
        ctx1 = UserTaskMemory(user_id="alice", task_id="task1")
        ctx2 = UserTaskMemory(user_id="alice", task_id="task2")
        assert ctx1.bank_id != ctx2.bank_id
        # Same user should share global bank
        assert ctx1.global_bank_id == ctx2.global_bank_id


class TestMemoryService:
    """Tests for MemoryService class."""

    @pytest.fixture
    def memory_service(self):
        """Create a memory service instance."""
        return MemoryService(hindsight_url="http://localhost:8888")

    @pytest.fixture
    def memory_ctx(self):
        """Create a test memory context."""
        return UserTaskMemory(user_id="test_user", task_id="test_task")

    @respx.mock
    @pytest.mark.asyncio
    async def test_retain_success(self, memory_service, memory_ctx):
        """Test successful memory retention."""
        respx.post("http://localhost:8888/retain").mock(
            return_value=Response(200, json={"status": "ok"})
        )

        result = await memory_service.retain(
            memory_ctx,
            content="User prefers technical analysis",
            context="stock_preferences",
        )

        assert result is True
        assert respx.calls.last.request.url.path == "/retain"

    @respx.mock
    @pytest.mark.asyncio
    async def test_retain_failure(self, memory_service, memory_ctx):
        """Test memory retention failure handling."""
        respx.post("http://localhost:8888/retain").mock(
            return_value=Response(500, json={"error": "Internal error"})
        )

        result = await memory_service.retain(
            memory_ctx,
            content="Some content",
        )

        assert result is False

    @respx.mock
    @pytest.mark.asyncio
    async def test_retain_globally(self, memory_service, memory_ctx):
        """Test storing memory in global bank."""
        respx.post("http://localhost:8888/retain").mock(
            return_value=Response(200, json={"status": "ok"})
        )

        await memory_service.retain(
            memory_ctx,
            content="User works in finance",
            store_globally=True,
        )

        # Check that global bank_id was used
        request_body = respx.calls.last.request.content.decode()
        assert "user:test_user:global" in request_body

    @respx.mock
    @pytest.mark.asyncio
    async def test_recall_success(self, memory_service, memory_ctx):
        """Test successful memory recall."""
        mock_memories = {
            "memories": [
                {
                    "content": "User prefers long-term investments",
                    "type": "preference",
                    "confidence": 0.95,
                    "timestamp": "2024-01-15T10:00:00Z",
                },
                {
                    "content": "User is interested in tech stocks",
                    "type": "preference",
                    "confidence": 0.87,
                },
            ]
        }
        respx.post("http://localhost:8888/recall").mock(
            return_value=Response(200, json=mock_memories)
        )

        memories = await memory_service.recall(
            memory_ctx,
            query="user investment preferences",
            include_global=False,
        )

        assert len(memories) == 2
        assert memories[0].content == "User prefers long-term investments"
        assert memories[0].confidence == 0.95
        assert memories[1].content == "User is interested in tech stocks"

    @respx.mock
    @pytest.mark.asyncio
    async def test_recall_with_global(self, memory_service, memory_ctx):
        """Test recall including global memories."""
        respx.post("http://localhost:8888/recall").mock(
            return_value=Response(200, json={
                "memories": [
                    {"content": "Task memory", "type": "world", "confidence": 0.9}
                ]
            })
        )

        await memory_service.recall(
            memory_ctx,
            query="test query",
            include_global=True,
        )

        # Should make two recall requests (task + global)
        assert len(respx.calls) == 2

    @respx.mock
    @pytest.mark.asyncio
    async def test_recall_deduplicates(self, memory_service, memory_ctx):
        """Test that recall deduplicates memories."""
        respx.post("http://localhost:8888/recall").mock(
            return_value=Response(200, json={
                "memories": [
                    {"content": "Duplicate memory", "type": "world", "confidence": 0.9}
                ]
            })
        )

        memories = await memory_service.recall(
            memory_ctx,
            query="test",
            include_global=True,
        )

        # Should deduplicate
        assert len(memories) == 1

    @respx.mock
    @pytest.mark.asyncio
    async def test_recall_empty_result(self, memory_service, memory_ctx):
        """Test recall with no results."""
        respx.post("http://localhost:8888/recall").mock(
            return_value=Response(200, json={"memories": []})
        )

        memories = await memory_service.recall(
            memory_ctx,
            query="nonexistent",
            include_global=False,
        )

        assert len(memories) == 0

    @respx.mock
    @pytest.mark.asyncio
    async def test_reflect_success(self, memory_service, memory_ctx):
        """Test successful reflection."""
        respx.post("http://localhost:8888/reflect").mock(
            return_value=Response(200, json={
                "reflection": "User appears to be a conservative investor focused on tech."
            })
        )

        result = await memory_service.reflect(
            memory_ctx,
            query="What did I learn about the user?",
        )

        assert result is not None
        assert "conservative investor" in result

    @respx.mock
    @pytest.mark.asyncio
    async def test_reflect_failure(self, memory_service, memory_ctx):
        """Test reflection failure handling."""
        respx.post("http://localhost:8888/reflect").mock(
            return_value=Response(500)
        )

        result = await memory_service.reflect(
            memory_ctx,
            query="test",
        )

        assert result is None

    @respx.mock
    @pytest.mark.asyncio
    async def test_store_user_fact(self, memory_service, memory_ctx):
        """Test storing a user fact."""
        respx.post("http://localhost:8888/retain").mock(
            return_value=Response(200, json={"status": "ok"})
        )

        result = await memory_service.store_user_fact(
            memory_ctx,
            fact="User has 10 years of trading experience",
            fact_type="background",
        )

        assert result is True
        # Should store in global bank
        request_body = respx.calls.last.request.content.decode()
        assert "global" in request_body

    @respx.mock
    @pytest.mark.asyncio
    async def test_get_user_context_with_memories(self, memory_service, memory_ctx):
        """Test getting user context summary."""
        respx.post("http://localhost:8888/recall").mock(
            return_value=Response(200, json={
                "memories": [
                    {"content": "User is risk-averse", "type": "preference", "confidence": 0.9},
                    {"content": "User prefers dividends", "type": "preference", "confidence": 0.85},
                ]
            })
        )

        context = await memory_service.get_user_context(
            memory_ctx,
            topic="investment style",
        )

        assert "Known information about this user:" in context
        assert "risk-averse" in context
        assert "dividends" in context

    @respx.mock
    @pytest.mark.asyncio
    async def test_get_user_context_no_memories(self, memory_service, memory_ctx):
        """Test getting user context with no memories."""
        respx.post("http://localhost:8888/recall").mock(
            return_value=Response(200, json={"memories": []})
        )

        context = await memory_service.get_user_context(memory_ctx)

        assert "No previous context" in context

    @pytest.mark.asyncio
    async def test_close(self, memory_service):
        """Test closing the memory service."""
        await memory_service.close()
        # Should not raise any errors


class TestMemoryDataclass:
    """Tests for the Memory dataclass."""

    def test_memory_creation(self):
        """Test creating a Memory object."""
        memory = Memory(
            content="Test content",
            memory_type="preference",
            confidence=0.85,
            timestamp="2024-01-15T10:00:00Z",
            metadata={"source": "conversation"},
        )

        assert memory.content == "Test content"
        assert memory.memory_type == "preference"
        assert memory.confidence == 0.85
        assert memory.timestamp == "2024-01-15T10:00:00Z"
        assert memory.metadata == {"source": "conversation"}

    def test_memory_optional_fields(self):
        """Test Memory with optional fields."""
        memory = Memory(
            content="Minimal memory",
            memory_type="world",
            confidence=0.5,
        )

        assert memory.timestamp is None
        assert memory.metadata is None
