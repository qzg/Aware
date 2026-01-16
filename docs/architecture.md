# System Architecture

Aware is a multi-agent voice-first interface built on LiveKit and Hindsight.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              User's Room                                 │
│                                                                          │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────────┐          │
│  │     User     │◄────►│ Voice Agent  │◄────►│  GUI Agent   │          │
│  │  (Browser)   │      │  (Python)    │      │  (Python)    │          │
│  └──────┬───────┘      └──────┬───────┘      └──────┬───────┘          │
│         │                     │                      │                  │
│         │              ┌──────▼───────┐             │                  │
│         │              │   Hindsight  │◄────────────┘                  │
│         │              │ Memory Bank  │                                │
│         │              └──────────────┘                                │
│         │                                                               │
│         ▼                                                               │
│  ┌─────────────────────────────────────────┐                           │
│  │         Dynamic GUI Renderer             │                           │
│  │    (React + LiveKit Data Channels)       │                           │
│  └─────────────────────────────────────────┘                           │
└─────────────────────────────────────────────────────────────────────────┘
```

## Components

### Frontend (React + TypeScript)

The frontend is a React application that:
- Connects to LiveKit rooms using the LiveKit React SDK
- Renders dynamic GUI components based on agent instructions
- Captures user voice input via WebRTC
- Receives GUI updates via LiveKit data channels

**Key Files:**
- `frontend/src/App.tsx` - Application entry point
- `frontend/src/components/AwareRoom.tsx` - Main room component
- `frontend/src/components/DynamicGUI.tsx` - GUI renderer
- `frontend/src/components/gui/*` - Individual GUI components

### Backend (Python)

The backend consists of:

1. **Agent Server** (`main.py`) - LiveKit Agents framework server
2. **API Server** (`api.py`) - REST API for session management
3. **Voice Agent** (`agents/voice_agent.py`) - Handles conversation
4. **GUI Agent** (`agents/gui_agent.py`) - Generates UI components
5. **Memory Service** (`services/memory.py`) - Hindsight integration
6. **Room Manager** (`services/room_manager.py`) - Multi-user rooms

### LiveKit

LiveKit provides:
- **WebRTC Rooms** - Real-time audio/video/data transport
- **Agents Framework** - Python SDK for building AI agents
- **Data Channels** - Reliable messaging between participants

### Hindsight

Hindsight provides:
- **Memory Banks** - Per-user, per-task memory isolation
- **Retain** - Store new memories with automatic extraction
- **Recall** - Multi-strategy memory retrieval
- **Reflect** - Generate insights from memories

## Data Flow

### 1. Session Creation

```
User clicks "Start Session"
       │
       ▼
Frontend → POST /sessions → Backend
       │
       ▼
RoomManager creates LiveKit room
       │
       ▼
Returns room_name, token, livekit_url
       │
       ▼
Frontend connects to LiveKit room
       │
       ▼
Agent server dispatches Voice + GUI agents
```

### 2. Voice Interaction

```
User speaks
    │
    ▼
WebRTC audio → LiveKit → Voice Agent
    │
    ▼
STT (Speech-to-Text) → Text
    │
    ▼
LLM processes with memory context
    │
    ▼
Response + Tool calls
    │
    ▼
TTS (Text-to-Speech) → User hears response
    │
    ▼
Data channel → GUI Agent → GUI updates
```

### 3. Memory Flow

```
Voice Agent learns user fact
         │
         ▼
MemoryService.store_user_fact()
         │
         ▼
Hindsight retain → Global memory bank
         │
         ▼
Future sessions recall this fact
```

### 4. GUI Updates

```
Voice Agent executes tool
         │
         ▼
Sends result via data channel
         │
         ▼
GUI Agent receives tool result
         │
         ▼
Generates GUI components
         │
         ▼
Publishes via data channel
         │
         ▼
Frontend receives and renders
```

## Multi-User Isolation

Each user session is isolated:

```
User Alice                          User Bob
    │                                   │
    ▼                                   ▼
Room: aware-alice-abc123          Room: aware-bob-xyz789
    │                                   │
    ├─ Voice Agent (alice)              ├─ Voice Agent (bob)
    ├─ GUI Agent (alice)                ├─ GUI Agent (bob)
    │                                   │
    ▼                                   ▼
Memory Banks:                      Memory Banks:
├─ user:alice:global               ├─ user:bob:global
├─ user:alice:task:abc123          ├─ user:bob:task:xyz789
```

## Technology Stack

| Component | Technology |
|-----------|------------|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Backend | Python 3.10+, FastAPI, LiveKit Agents |
| Real-time | LiveKit (WebRTC) |
| Memory | Hindsight |
| LLM | OpenAI GPT-4o-mini (configurable) |
| STT | Deepgram Nova |
| TTS | Cartesia Sonic |

## Scalability Considerations

- **Horizontal Scaling**: Agent server supports multiple workers
- **Room Isolation**: Each room is independent
- **Memory Partitioning**: Per-user banks prevent cross-talk
- **Stateless API**: REST API is stateless, can be load-balanced
