"""REST API server for Aware frontend.

Handles session management, token generation, and user endpoints.
"""

import logging
import os
from contextlib import asynccontextmanager
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config import get_config
from services.memory import MemoryService, UserTaskMemory
from services.room_manager import RoomManager

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global services
config = get_config()
memory_service: Optional[MemoryService] = None
room_manager: Optional[RoomManager] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    global memory_service, room_manager

    # Initialize services
    memory_service = MemoryService(hindsight_url=config.hindsight.url)
    room_manager = RoomManager(
        livekit_url=config.livekit.url,
        api_key=config.livekit.api_key,
        api_secret=config.livekit.api_secret,
    )

    logger.info("API server started")
    yield

    # Cleanup
    if memory_service:
        await memory_service.close()
    logger.info("API server stopped")


# Create FastAPI app
app = FastAPI(
    title="Aware API",
    description="Voice-First AI GUI System API",
    version="0.1.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class CreateSessionRequest(BaseModel):
    user_id: str
    task_description: Optional[str] = None


class CreateSessionResponse(BaseModel):
    room_name: str
    task_id: str
    token: str
    livekit_url: str


class SessionInfo(BaseModel):
    user_id: str
    room_name: str
    task_id: str
    task_description: Optional[str]


class MemoryQuery(BaseModel):
    query: str
    include_global: bool = True
    limit: int = 10


class MemoryStore(BaseModel):
    content: str
    context: Optional[str] = None
    store_globally: bool = False


class UserFactStore(BaseModel):
    fact: str
    fact_type: str = "preference"


# API Endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "aware-api"}


@app.post("/sessions", response_model=CreateSessionResponse)
async def create_session(request: CreateSessionRequest):
    """Create a new user session with a LiveKit room."""
    if not room_manager:
        raise HTTPException(status_code=503, detail="Service not initialized")

    try:
        room_name, task_id, token = await room_manager.create_user_session(
            user_id=request.user_id,
            task_description=request.task_description,
        )

        return CreateSessionResponse(
            room_name=room_name,
            task_id=task_id,
            token=token,
            livekit_url=config.livekit.url,
        )
    except Exception as e:
        logger.error(f"Failed to create session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sessions/{room_name}", response_model=SessionInfo)
async def get_session(room_name: str):
    """Get session information."""
    if not room_manager:
        raise HTTPException(status_code=503, detail="Service not initialized")

    session = room_manager.get_session(room_name)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return SessionInfo(
        user_id=session.user_id,
        room_name=session.room_name,
        task_id=session.task_id,
        task_description=session.task_description,
    )


@app.delete("/sessions/{room_name}")
async def end_session(room_name: str):
    """End a user session."""
    if not room_manager:
        raise HTTPException(status_code=503, detail="Service not initialized")

    success = await room_manager.end_session(room_name)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")

    return {"status": "ended", "room_name": room_name}


@app.get("/users/{user_id}/sessions", response_model=list[SessionInfo])
async def get_user_sessions(user_id: str):
    """Get all active sessions for a user."""
    if not room_manager:
        raise HTTPException(status_code=503, detail="Service not initialized")

    sessions = room_manager.get_user_sessions(user_id)
    return [
        SessionInfo(
            user_id=s.user_id,
            room_name=s.room_name,
            task_id=s.task_id,
            task_description=s.task_description,
        )
        for s in sessions
    ]


@app.post("/memory/{user_id}/{task_id}/recall")
async def recall_memories(user_id: str, task_id: str, query: MemoryQuery):
    """Recall memories for a user/task context."""
    if not memory_service:
        raise HTTPException(status_code=503, detail="Service not initialized")

    memory_ctx = UserTaskMemory(user_id=user_id, task_id=task_id)

    try:
        memories = await memory_service.recall(
            memory_ctx,
            query=query.query,
            include_global=query.include_global,
            limit=query.limit,
        )

        return {
            "query": query.query,
            "memories": [
                {
                    "content": m.content,
                    "type": m.memory_type,
                    "confidence": m.confidence,
                    "timestamp": m.timestamp,
                }
                for m in memories
            ],
        }
    except Exception as e:
        logger.error(f"Failed to recall memories: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/memory/{user_id}/{task_id}/retain")
async def retain_memory(user_id: str, task_id: str, memory: MemoryStore):
    """Store a memory for a user/task context."""
    if not memory_service:
        raise HTTPException(status_code=503, detail="Service not initialized")

    memory_ctx = UserTaskMemory(user_id=user_id, task_id=task_id)

    try:
        success = await memory_service.retain(
            memory_ctx,
            content=memory.content,
            context=memory.context,
            store_globally=memory.store_globally,
        )

        if success:
            return {"status": "stored", "content": memory.content}
        else:
            raise HTTPException(status_code=500, detail="Failed to store memory")
    except Exception as e:
        logger.error(f"Failed to retain memory: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/memory/{user_id}/{task_id}/fact")
async def store_user_fact(user_id: str, task_id: str, fact: UserFactStore):
    """Store a learned fact about the user."""
    if not memory_service:
        raise HTTPException(status_code=503, detail="Service not initialized")

    memory_ctx = UserTaskMemory(user_id=user_id, task_id=task_id)

    try:
        success = await memory_service.store_user_fact(
            memory_ctx,
            fact=fact.fact,
            fact_type=fact.fact_type,
        )

        if success:
            return {"status": "stored", "fact": fact.fact, "type": fact.fact_type}
        else:
            raise HTTPException(status_code=500, detail="Failed to store fact")
    except Exception as e:
        logger.error(f"Failed to store fact: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/memory/{user_id}/context")
async def get_user_context(user_id: str, topic: Optional[str] = None):
    """Get user context summary."""
    if not memory_service:
        raise HTTPException(status_code=503, detail="Service not initialized")

    # Use a dummy task_id for global context retrieval
    memory_ctx = UserTaskMemory(user_id=user_id, task_id="context")

    try:
        context = await memory_service.get_user_context(memory_ctx, topic)
        return {"user_id": user_id, "topic": topic, "context": context}
    except Exception as e:
        logger.error(f"Failed to get user context: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
    )
