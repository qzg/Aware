# Aware - Voice-First AI GUI System

## Project Overview

Aware is a voice-first AI GUI system where users interact primarily through voice and see a dynamically generated GUI. The system uses:

- **LiveKit** - Real-time communication platform for multi-participant rooms
- **Hindsight** - Agent memory system for learning and retaining user context

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User's Room                              │
│  ┌─────────┐    ┌──────────────┐    ┌──────────────┐           │
│  │  User   │◄──►│ Voice Agent  │◄──►│  GUI Agent   │           │
│  │(Browser)│    │  (Python)    │    │  (Python)    │           │
│  └────┬────┘    └──────┬───────┘    └──────┬───────┘           │
│       │                │                    │                   │
│       │         ┌──────▼───────┐           │                   │
│       │         │   Hindsight  │◄──────────┘                   │
│       │         │Memory Service│                               │
│       │         └──────────────┘                               │
│       │                                                         │
│       ▼                                                         │
│  ┌─────────────────────────────────────────┐                   │
│  │          Dynamic GUI Renderer            │                   │
│  │  (React components from GUI Agent)       │                   │
│  └─────────────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────────────┘
```

## Key Components

### Backend (`/backend`)
- `agents/voice_agent.py` - Voice AI agent handling conversation
- `agents/gui_agent.py` - GUI generation agent
- `services/memory.py` - Hindsight integration for per-user/task memory
- `services/room_manager.py` - Multi-user room management
- `main.py` - Agent server entry point

### Frontend (`/frontend`)
- React application with LiveKit integration
- Dynamic GUI renderer that interprets GUI agent instructions
- Voice interface components

## Documentation Notes (Differences from Training Data)

### LiveKit Agents Framework (v1.3.x - January 2026)
- Uses `AgentServer` and `AgentSession` classes (newer API)
- `@server.rtc_session()` decorator for session handlers
- STT/LLM/TTS configured via inference strings: `"openai/gpt-4.1-mini"`
- Supports `livekit-plugins-noise-cancellation~=0.2`
- Console mode: `python agent.py console` for local testing
- Dev mode: `python agent.py dev` for cloud deployment

### Hindsight Memory System (Latest)
- Memory banks identified by `bank_id` for multi-tenant isolation
- Three core operations: `retain`, `recall`, `reflect`
- Four memory types: world, experiences, opinions, observations
- Docker deployment on ports 8888 (API) and 9999 (UI)
- Supports OpenAI, Anthropic, Gemini, Groq, Ollama providers
- Python: `pip install hindsight-all` or `hindsight-api`
- Node.js: `npm install @vectorize-io/hindsight-client`

## Memory Organization

Memory banks follow the pattern: `user:{user_id}:task:{task_id}`

This enables:
- Per-user memory isolation
- Multiple concurrent tasks per user
- Cross-task user preference learning via `user:{user_id}:global`

## Running the System

### Prerequisites
- Python 3.10+
- Node.js 20+
- Docker (for Hindsight)
- LiveKit Cloud account or local LiveKit server

### Start Hindsight
```bash
docker run -p 8888:8888 -p 9999:9999 \
  -e HINDSIGHT_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e HINDSIGHT_API_LLM_MODEL=gpt-4o-mini \
  ghcr.io/vectorize-io/hindsight:latest
```

### Start Backend
```bash
cd backend
pip install -r requirements.txt
python main.py dev
```

### Start Frontend
```bash
cd frontend
npm install
npm run dev
```

## Example Use Case: Stock Market Analysis

User: "I'd like to analyze recent stock market trends for IBM"

The system will:
1. Voice agent engages in conversation to understand requirements
2. Learns user preferences (time range, metrics of interest)
3. GUI agent generates appropriate visualization components
4. Memory system stores learned facts about user for future sessions
