# REST API Reference

The Aware backend exposes a REST API for session management and memory operations.

**Base URL:** `http://localhost:8080`

## Health Check

### GET /health

Check if the API server is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "aware-api"
}
```

---

## Sessions

### POST /sessions

Create a new user session with a LiveKit room.

**Request Body:**
```json
{
  "user_id": "string (required)",
  "task_description": "string (optional)"
}
```

**Response:**
```json
{
  "room_name": "aware-user123-abc12345",
  "task_id": "abc12345",
  "token": "eyJhbGciOiJIUzI1...",
  "livekit_url": "ws://localhost:7880"
}
```

**Example:**
```bash
curl -X POST http://localhost:8080/sessions \
  -H "Content-Type: application/json" \
  -d '{"user_id": "alice", "task_description": "Analyze IBM stock"}'
```

---

### GET /sessions/{room_name}

Get information about an existing session.

**Response:**
```json
{
  "user_id": "alice",
  "room_name": "aware-alice-abc12345",
  "task_id": "abc12345",
  "task_description": "Analyze IBM stock"
}
```

---

### DELETE /sessions/{room_name}

End a user session and clean up the room.

**Response:**
```json
{
  "status": "ended",
  "room_name": "aware-alice-abc12345"
}
```

---

### GET /users/{user_id}/sessions

Get all active sessions for a user.

**Response:**
```json
[
  {
    "user_id": "alice",
    "room_name": "aware-alice-abc12345",
    "task_id": "abc12345",
    "task_description": "Analyze IBM stock"
  },
  {
    "user_id": "alice",
    "room_name": "aware-alice-def67890",
    "task_id": "def67890",
    "task_description": "Compare tech stocks"
  }
]
```

---

## Memory Operations

### POST /memory/{user_id}/{task_id}/recall

Retrieve relevant memories for a query.

**Request Body:**
```json
{
  "query": "string (required)",
  "include_global": true,
  "limit": 10
}
```

**Response:**
```json
{
  "query": "user preferences",
  "memories": [
    {
      "content": "User prefers technical analysis",
      "type": "preference",
      "confidence": 0.95,
      "timestamp": "2024-01-15T10:00:00Z"
    }
  ]
}
```

---

### POST /memory/{user_id}/{task_id}/retain

Store a new memory.

**Request Body:**
```json
{
  "content": "string (required)",
  "context": "string (optional)",
  "store_globally": false
}
```

**Response:**
```json
{
  "status": "stored",
  "content": "User prefers long-term investments"
}
```

---

### POST /memory/{user_id}/{task_id}/fact

Store a learned fact about the user (always stored globally).

**Request Body:**
```json
{
  "fact": "string (required)",
  "fact_type": "preference|opinion|background|expertise"
}
```

**Response:**
```json
{
  "status": "stored",
  "fact": "User has 10 years of trading experience",
  "type": "background"
}
```

---

### GET /memory/{user_id}/context

Get a summary of what the system knows about a user.

**Query Parameters:**
- `topic` (optional): Focus the context on a specific topic

**Response:**
```json
{
  "user_id": "alice",
  "topic": "investments",
  "context": "Known information about this user:\n- User prefers long-term investments\n- User is interested in tech stocks"
}
```

---

## Error Responses

All endpoints may return error responses in the following format:

**400 Bad Request:**
```json
{
  "detail": "Validation error message"
}
```

**404 Not Found:**
```json
{
  "detail": "Session not found"
}
```

**500 Internal Server Error:**
```json
{
  "detail": "Error description"
}
```

**503 Service Unavailable:**
```json
{
  "detail": "Service not initialized"
}
```
