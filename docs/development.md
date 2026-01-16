# Development Guide

This guide covers setting up a development environment for Aware.

## Prerequisites

- Python 3.10+
- Node.js 20+
- Docker (for Hindsight)
- Git

## Project Structure

```
Aware/
├── backend/
│   ├── agents/
│   │   ├── voice_agent.py    # Voice conversation agent
│   │   ├── gui_agent.py      # GUI generation agent
│   │   └── tools.py          # Agent tool definitions
│   ├── services/
│   │   ├── memory.py         # Hindsight integration
│   │   └── room_manager.py   # LiveKit room management
│   ├── tests/                # Backend tests
│   ├── api.py                # REST API server
│   ├── main.py               # Agent server
│   ├── config.py             # Configuration
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── gui/          # Dynamic GUI components
│   │   │   ├── AwareRoom.tsx
│   │   │   ├── DynamicGUI.tsx
│   │   │   └── ...
│   │   ├── types.ts          # TypeScript definitions
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
├── docs/                     # Documentation
├── docker-compose.yml
├── CLAUDE.md
└── README.md
```

## Local Development Setup

### 1. Clone and Setup

```bash
git clone <repository-url>
cd Aware
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env.local
```

Edit `.env.local`:
```env
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secret
HINDSIGHT_URL=http://localhost:8888
OPENAI_API_KEY=your-api-key
```

### 3. Frontend Setup

```bash
cd frontend
npm install
```

### 4. Start Development Services

**Terminal 1 - LiveKit Server:**
```bash
# Install LiveKit CLI if needed
# macOS: brew install livekit-cli
# Linux: curl -sSL https://get.livekit.io/cli | bash

livekit-server --dev
```

**Terminal 2 - Hindsight:**
```bash
docker run -p 8888:8888 -p 9999:9999 \
  -e HINDSIGHT_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e HINDSIGHT_API_LLM_MODEL=gpt-4o-mini \
  ghcr.io/vectorize-io/hindsight:latest
```

**Terminal 3 - Backend API:**
```bash
cd backend
source venv/bin/activate
python api.py
```

**Terminal 4 - Agent Server:**
```bash
cd backend
source venv/bin/activate
python main.py dev
```

**Terminal 5 - Frontend:**
```bash
cd frontend
npm run dev
```

### 5. Access the Application

- Frontend: http://localhost:5173
- API: http://localhost:8080
- Hindsight UI: http://localhost:9999

## Development Workflow

### Adding a New Tool

1. Define the tool in `backend/agents/tools.py`:
```python
def get_my_tools():
    return [{
        "type": "function",
        "function": {
            "name": "my_tool",
            "description": "Does something useful",
            "parameters": {
                "type": "object",
                "properties": {
                    "param1": {"type": "string"}
                },
                "required": ["param1"]
            }
        }
    }]

async def execute_my_tool(arguments):
    # Implementation
    return {"result": "..."}
```

2. Register in voice agent:
```python
# In voice_agent.py
def get_tools(self):
    tools = get_stock_tools()
    tools.extend(get_my_tools())
    return tools
```

3. Handle in GUI agent:
```python
# In gui_agent.py
async def _handle_tool_result(self, payload):
    if payload.get("tool") == "my_tool":
        await self._render_my_tool_result(payload["result"])
```

### Adding a New GUI Component

1. Create component in `frontend/src/components/gui/MyComponent.tsx`

2. Add types in `frontend/src/types.ts`:
```typescript
export interface MyComponentProps {
  myProp: string
}
```

3. Register in `DynamicGUI.tsx`:
```typescript
case 'mycomponent':
  return <MyComponent {...(props as MyComponentProps)} />
```

4. Export from `frontend/src/components/gui/index.ts`

### Code Style

**Python:**
- Use type hints
- Follow PEP 8
- Use async/await for I/O operations

**TypeScript:**
- Use strict mode
- Define interfaces for props
- Use functional components with hooks

## Debugging

### Backend Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Frontend Debugging

Use React DevTools and browser console. Data channel messages are logged:
```typescript
console.log('GUI update received:', data)
```

### LiveKit Debugging

```bash
# Enable verbose logging
LIVEKIT_LOG_LEVEL=debug livekit-server --dev
```

### Hindsight Debugging

Access the UI at http://localhost:9999 to:
- View memory banks
- Inspect stored memories
- Test recall queries

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `LIVEKIT_URL` | LiveKit server URL | `ws://localhost:7880` |
| `LIVEKIT_API_KEY` | LiveKit API key | `devkey` |
| `LIVEKIT_API_SECRET` | LiveKit API secret | `secret` |
| `HINDSIGHT_URL` | Hindsight API URL | `http://localhost:8888` |
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `DEFAULT_LLM_MODEL` | LLM model to use | `gpt-4o-mini` |
