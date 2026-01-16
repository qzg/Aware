# Aware - Voice-First AI GUI System

A prototype for the future of computer interfaces: voice-first interaction with dynamically generated GUIs powered by AI agents.

## Overview

Aware demonstrates a new paradigm for human-computer interaction where:

- **Voice is primary**: Users interact naturally through speech
- **GUI is dynamic**: The interface adapts in real-time based on conversation context
- **AI agents collaborate**: Voice agent understands intent, GUI agent renders appropriate visualizations
- **Memory persists**: User preferences and context are remembered across sessions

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

## Technology Stack

- **[LiveKit](https://livekit.io/)**: Real-time communication platform
  - WebRTC-based rooms for multi-participant interaction
  - Agents framework for AI participants
  - Data channels for agent-to-frontend communication

- **[Hindsight](https://github.com/vectorize-io/hindsight)**: Agent memory system
  - Biomimetic memory organization (world, experiences, opinions, observations)
  - Retain/Recall/Reflect operations
  - Per-user, per-task memory isolation

- **React + TypeScript**: Dynamic frontend
  - LiveKit React SDK for room integration
  - Recharts for data visualization
  - Tailwind CSS for styling

## Quick Start

### Prerequisites

- Docker and Docker Compose
- OpenAI API key (for LLM and Hindsight)
- Node.js 20+ (for local development)
- Python 3.10+ (for local development)

### Using Docker Compose (Recommended)

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Aware
   ```

2. Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY=your-api-key
   ```

3. Start all services:
   ```bash
   docker-compose up
   ```

4. Open http://localhost:3000 in your browser

### Local Development

#### Start LiveKit Server

```bash
# Install LiveKit CLI
brew install livekit-cli  # macOS
# or
curl -sSL https://get.livekit.io/cli | bash  # Linux

# Run in development mode
livekit-server --dev
```

#### Start Hindsight

```bash
docker run -p 8888:8888 -p 9999:9999 \
  -e HINDSIGHT_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e HINDSIGHT_API_LLM_MODEL=gpt-4o-mini \
  ghcr.io/vectorize-io/hindsight:latest
```

#### Start Backend

```bash
cd backend
cp .env.example .env.local
# Edit .env.local with your API keys

pip install -r requirements.txt

# Start API server
python api.py

# In another terminal, start agents
python main.py dev
```

#### Start Frontend

```bash
cd frontend
npm install
npm run dev
```

## Usage Example: Stock Market Analysis

1. Enter your name and click "Start Session"
2. Say: "I'd like to analyze recent stock market trends for IBM"
3. The voice agent will ask clarifying questions:
   - What time period are you interested in?
   - Are you looking at price trends, volume, or both?
   - Would you like to compare IBM to other stocks?
4. As you respond, the GUI dynamically updates with:
   - Price charts
   - Comparison tables
   - News cards
5. Your preferences are remembered for future sessions

## Multi-User Support

Each user gets their own isolated LiveKit room with:
- Dedicated voice and GUI agents
- Per-task memory banks in Hindsight
- Global user preferences across tasks

Memory bank pattern: `user:{user_id}:task:{task_id}`

## Project Structure

```
Aware/
├── backend/
│   ├── agents/
│   │   ├── voice_agent.py    # Voice conversation agent
│   │   ├── gui_agent.py      # GUI generation agent
│   │   └── tools.py          # Tool definitions
│   ├── services/
│   │   ├── memory.py         # Hindsight integration
│   │   └── room_manager.py   # LiveKit room management
│   ├── api.py                # REST API for frontend
│   ├── main.py               # Agent server entry point
│   └── config.py             # Configuration
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── gui/          # Dynamic GUI components
│   │   │   ├── AwareRoom.tsx # Main room component
│   │   │   └── ...
│   │   ├── types.ts          # TypeScript definitions
│   │   └── App.tsx           # Application entry
│   └── ...
├── docker-compose.yml        # Full stack deployment
├── CLAUDE.md                 # Developer documentation
└── README.md                 # This file
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `LIVEKIT_URL` | LiveKit server WebSocket URL | `ws://localhost:7880` |
| `LIVEKIT_API_KEY` | LiveKit API key | `devkey` |
| `LIVEKIT_API_SECRET` | LiveKit API secret | `secret` |
| `HINDSIGHT_URL` | Hindsight API URL | `http://localhost:8888` |
| `OPENAI_API_KEY` | OpenAI API key | Required |

## Extending the System

### Adding New GUI Components

1. Create a new component in `frontend/src/components/gui/`
2. Add the type to `frontend/src/types.ts`
3. Register in `frontend/src/components/DynamicGUI.tsx`
4. Add generation logic in `backend/agents/gui_agent.py`

### Adding New Tools

1. Define the tool in `backend/agents/tools.py`
2. Add to the voice agent's tool list
3. Implement the execution logic
4. Update GUI agent to visualize results

## License

MIT

## Acknowledgments

- [LiveKit](https://livekit.io/) for the real-time infrastructure
- [Vectorize.io](https://vectorize.io/) for the Hindsight memory system
