# Memory Management

Aware uses Hindsight for persistent, per-user memory management.

## Overview

Hindsight provides:
- **Biomimetic memory** - Organized like human memory
- **Multi-strategy retrieval** - Semantic, keyword, graph, and temporal
- **Automatic extraction** - LLM-powered fact extraction
- **Cross-session persistence** - Memories survive restarts

## Memory Organization

### Memory Banks

Memories are organized into banks for isolation:

```
user:{user_id}:global     → User-wide preferences
user:{user_id}:task:{id}  → Task-specific context
```

**Example:**
```
user:alice:global          → "Prefers technical analysis"
user:alice:task:abc123     → "Analyzing IBM stock trends"
user:alice:task:def456     → "Comparing cloud providers"
```

### Memory Types

Hindsight organizes memories into four pathways:

| Type | Description | Example |
|------|-------------|---------|
| **World** | Universal facts | "IBM is a technology company" |
| **Experiences** | Agent's behavioral history | "User asked about dividends" |
| **Opinion** | Beliefs with confidence | "User seems risk-averse (0.85)" |
| **Observation** | Complex mental models | "User prefers long-term value investing" |

## Core Operations

### Retain

Store new information into memory.

```python
await memory_service.retain(
    memory_ctx,
    content="User prefers technical analysis over fundamental",
    context="investment_style",
    store_globally=True  # Store in user's global bank
)
```

Hindsight automatically:
- Extracts entities and relationships
- Generates embeddings
- Links to existing memories
- Timestamps for temporal queries

### Recall

Retrieve relevant memories.

```python
memories = await memory_service.recall(
    memory_ctx,
    query="user investment preferences",
    include_global=True,  # Search both task and global
    limit=10
)

for mem in memories:
    print(f"{mem.content} (confidence: {mem.confidence})")
```

Recall uses four parallel strategies:
1. **Semantic** - Vector similarity search
2. **Keyword** - BM25 text matching
3. **Graph** - Entity and relationship traversal
4. **Temporal** - Time-based filtering

Results are merged via reciprocal rank fusion.

### Reflect

Generate insights from existing memories.

```python
insight = await memory_service.reflect(
    memory_ctx,
    query="What did I learn about the user's investment style?"
)
# Returns: "User appears to be a conservative investor focused on..."
```

## Memory in Practice

### Voice Agent Memory Usage

```python
class VoiceAgent:
    async def on_session_start(self):
        # Load user context
        context = await self.memory_service.get_user_context(
            self.memory_ctx,
            topic="general preferences"
        )
        self.instructions += f"\n{context}"

    async def on_user_message(self, message):
        # Check for preferences to learn
        await self._analyze_for_user_facts(message)

        # Recall relevant memories
        memories = await self.memory_service.recall(
            self.memory_ctx,
            query=message,
            include_global=True
        )

    async def on_session_end(self):
        # Reflect on conversation
        await self.memory_service.reflect(
            self.memory_ctx,
            query="What should I remember?"
        )
```

### Storing User Facts

When the agent learns something about the user:

```python
# Detected: "I prefer technical analysis"
await memory_service.store_user_fact(
    memory_ctx,
    fact="User prefers technical analysis",
    fact_type="preference"
)
```

Fact types:
- `preference` - User preferences
- `opinion` - User opinions/beliefs
- `background` - User background info
- `expertise` - User's areas of knowledge

### Getting User Context

Before responding, get relevant context:

```python
context = await memory_service.get_user_context(
    memory_ctx,
    topic="investment style"
)

# Returns:
# "Known information about this user:
# - User prefers technical analysis
# - User is interested in tech stocks
# - User has a long-term investment horizon"
```

## Multi-User Isolation

Each user's memories are completely isolated:

```python
# Alice's context
alice_ctx = UserTaskMemory(user_id="alice", task_id="task1")
alice_ctx.bank_id      # "user:alice:task:task1"
alice_ctx.global_bank  # "user:alice:global"

# Bob's context
bob_ctx = UserTaskMemory(user_id="bob", task_id="task1")
bob_ctx.bank_id        # "user:bob:task:task1"
bob_ctx.global_bank    # "user:bob:global"

# No cross-contamination possible
```

## Best Practices

### What to Remember

**Do store:**
- User preferences (display format, analysis style)
- User background (profession, experience level)
- User opinions (risk tolerance, investment thesis)
- Conversation context for the current task

**Don't store:**
- Sensitive personal information
- Credentials or API keys
- Temporary or ephemeral data

### Memory Hygiene

```python
# Store with context for better recall
await memory_service.retain(
    memory_ctx,
    content="User prefers candlestick charts",
    context="chart_preferences"  # Helps with targeted recall
)

# Use global for cross-task knowledge
await memory_service.store_user_fact(
    memory_ctx,
    fact="User has 10 years trading experience",
    fact_type="background"  # Goes to global bank
)
```

### Performance Tips

1. **Limit recall results** - Use `limit=5-10` for most queries
2. **Be specific** - More specific queries = better results
3. **Use global wisely** - Only truly universal facts go global
4. **Batch operations** - Group related retains when possible

## Debugging

### View Memory Banks

Access Hindsight UI at http://localhost:9999:
- Browse all memory banks
- Search within banks
- View memory details and links

### Manual Recall Test

```python
memories = await memory_service.recall(
    memory_ctx,
    query="test query",
    include_global=True,
    limit=20
)

for m in memories:
    print(f"[{m.confidence:.2f}] {m.content}")
```

### Check Bank Contents

```bash
curl -X POST http://localhost:8888/recall \
  -H "Content-Type: application/json" \
  -d '{"bank_id": "user:alice:global", "query": "*"}'
```
