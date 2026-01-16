"""Hindsight memory service integration for per-user, per-task memory management."""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional

import httpx

logger = logging.getLogger(__name__)


@dataclass
class Memory:
    """Represents a retrieved memory."""
    content: str
    memory_type: str  # world, experience, opinion, observation
    confidence: float
    timestamp: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


@dataclass
class UserTaskMemory:
    """Memory context for a specific user and task."""
    user_id: str
    task_id: str

    @property
    def bank_id(self) -> str:
        """Get the Hindsight bank ID for this user/task combination."""
        return f"user:{self.user_id}:task:{self.task_id}"

    @property
    def global_bank_id(self) -> str:
        """Get the global bank ID for user-wide memories."""
        return f"user:{self.user_id}:global"


class MemoryService:
    """Service for managing agent memories via Hindsight."""

    def __init__(self, hindsight_url: str = "http://localhost:8888"):
        self.base_url = hindsight_url.rstrip("/")
        self.client = httpx.AsyncClient(timeout=30.0)

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

    async def retain(
        self,
        memory_ctx: UserTaskMemory,
        content: str,
        context: Optional[str] = None,
        store_globally: bool = False,
    ) -> bool:
        """
        Store a new memory.

        Args:
            memory_ctx: User/task memory context
            content: The content to remember
            context: Optional context about the memory
            store_globally: If True, also store in user's global memory bank

        Returns:
            True if successful, False otherwise
        """
        bank_id = memory_ctx.global_bank_id if store_globally else memory_ctx.bank_id

        payload = {
            "bank_id": bank_id,
            "content": content,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        if context:
            payload["context"] = context

        try:
            response = await self.client.post(
                f"{self.base_url}/retain",
                json=payload,
            )
            response.raise_for_status()
            logger.info(f"Stored memory in bank {bank_id}: {content[:50]}...")
            return True
        except httpx.HTTPError as e:
            logger.error(f"Failed to store memory: {e}")
            return False

    async def recall(
        self,
        memory_ctx: UserTaskMemory,
        query: str,
        include_global: bool = True,
        limit: int = 10,
    ) -> list[Memory]:
        """
        Retrieve relevant memories.

        Args:
            memory_ctx: User/task memory context
            query: The query to search for
            include_global: If True, also search user's global memories
            limit: Maximum number of memories to return

        Returns:
            List of relevant memories
        """
        memories = []

        # Search task-specific memory
        task_memories = await self._recall_from_bank(
            memory_ctx.bank_id, query, limit
        )
        memories.extend(task_memories)

        # Optionally search global user memory
        if include_global:
            global_memories = await self._recall_from_bank(
                memory_ctx.global_bank_id, query, limit
            )
            memories.extend(global_memories)

        # Sort by confidence and deduplicate
        seen = set()
        unique_memories = []
        for mem in sorted(memories, key=lambda m: m.confidence, reverse=True):
            if mem.content not in seen:
                seen.add(mem.content)
                unique_memories.append(mem)

        return unique_memories[:limit]

    async def _recall_from_bank(
        self,
        bank_id: str,
        query: str,
        limit: int,
    ) -> list[Memory]:
        """Retrieve memories from a specific bank."""
        try:
            response = await self.client.post(
                f"{self.base_url}/recall",
                json={
                    "bank_id": bank_id,
                    "query": query,
                    "limit": limit,
                },
            )
            response.raise_for_status()
            data = response.json()

            memories = []
            for item in data.get("memories", []):
                memories.append(Memory(
                    content=item.get("content", ""),
                    memory_type=item.get("type", "world"),
                    confidence=item.get("confidence", 0.5),
                    timestamp=item.get("timestamp"),
                    metadata=item.get("metadata"),
                ))
            return memories
        except httpx.HTTPError as e:
            logger.warning(f"Failed to recall from bank {bank_id}: {e}")
            return []

    async def reflect(
        self,
        memory_ctx: UserTaskMemory,
        query: str,
    ) -> Optional[str]:
        """
        Reflect on memories to form new insights.

        Args:
            memory_ctx: User/task memory context
            query: The reflection query

        Returns:
            The reflection result, or None if failed
        """
        try:
            response = await self.client.post(
                f"{self.base_url}/reflect",
                json={
                    "bank_id": memory_ctx.bank_id,
                    "query": query,
                },
            )
            response.raise_for_status()
            data = response.json()
            return data.get("reflection")
        except httpx.HTTPError as e:
            logger.error(f"Failed to reflect: {e}")
            return None

    async def store_user_fact(
        self,
        memory_ctx: UserTaskMemory,
        fact: str,
        fact_type: str = "preference",
    ) -> bool:
        """
        Store a learned fact about the user in their global memory.

        Args:
            memory_ctx: User/task memory context
            fact: The fact to store
            fact_type: Type of fact (preference, opinion, background, etc.)

        Returns:
            True if successful
        """
        context = f"User {fact_type} learned during task {memory_ctx.task_id}"
        return await self.retain(
            memory_ctx,
            content=fact,
            context=context,
            store_globally=True,
        )

    async def get_user_context(
        self,
        memory_ctx: UserTaskMemory,
        topic: Optional[str] = None,
    ) -> str:
        """
        Get a summary of what we know about the user relevant to a topic.

        Args:
            memory_ctx: User/task memory context
            topic: Optional topic to focus on

        Returns:
            A formatted string of relevant user context
        """
        query = topic or "user preferences and background"
        memories = await self.recall(memory_ctx, query, include_global=True)

        if not memories:
            return "No previous context available for this user."

        context_parts = ["Known information about this user:"]
        for mem in memories[:5]:  # Top 5 most relevant
            context_parts.append(f"- {mem.content}")

        return "\n".join(context_parts)
