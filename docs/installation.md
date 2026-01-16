# Installation Guide

Detailed installation instructions for Aware.

## System Requirements

### Minimum Requirements
- CPU: 2 cores
- RAM: 4 GB
- Storage: 2 GB free space
- OS: Linux, macOS, or Windows with WSL2

### Recommended
- CPU: 4+ cores
- RAM: 8+ GB
- SSD storage

## Installation Methods

### Method 1: Docker Compose (Recommended)

This is the easiest way to get started.

**Prerequisites:**
- Docker 20.10+
- Docker Compose 2.0+

**Steps:**

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Aware
   ```

2. Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY=sk-your-api-key
   ```

3. Start all services:
   ```bash
   docker-compose up -d
   ```

4. Verify services are running:
   ```bash
   docker-compose ps
   ```

5. Access the application:
   - Frontend: http://localhost:3000
   - API: http://localhost:8080
   - Hindsight UI: http://localhost:9999

**Stopping:**
```bash
docker-compose down
```

---

### Method 2: Local Development

For development and debugging.

**Prerequisites:**
- Python 3.10+
- Node.js 20+
- Docker (for Hindsight only)

#### Step 1: Clone Repository

```bash
git clone <repository-url>
cd Aware
```

#### Step 2: Install LiveKit Server

**macOS:**
```bash
brew install livekit
```

**Linux:**
```bash
curl -sSL https://get.livekit.io | bash
```

**Windows:**
Use WSL2 and follow Linux instructions.

#### Step 3: Start Hindsight

```bash
docker run -d --name hindsight \
  -p 8888:8888 -p 9999:9999 \
  -e HINDSIGHT_API_LLM_API_KEY=$OPENAI_API_KEY \
  -e HINDSIGHT_API_LLM_MODEL=gpt-4o-mini \
  -v hindsight-data:/home/hindsight/.pg0 \
  ghcr.io/vectorize-io/hindsight:latest
```

#### Step 4: Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Linux/macOS)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create config
cp .env.example .env.local
```

Edit `.env.local`:
```env
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secret
HINDSIGHT_URL=http://localhost:8888
OPENAI_API_KEY=sk-your-api-key
```

#### Step 5: Setup Frontend

```bash
cd frontend
npm install
```

#### Step 6: Start Services

Open multiple terminals:

**Terminal 1 - LiveKit:**
```bash
livekit-server --dev
```

**Terminal 2 - Backend API:**
```bash
cd backend
source venv/bin/activate
python api.py
```

**Terminal 3 - Agent Server:**
```bash
cd backend
source venv/bin/activate
python main.py dev
```

**Terminal 4 - Frontend:**
```bash
cd frontend
npm run dev
```

---

### Method 3: Cloud Deployment

For production deployments.

#### LiveKit Cloud

1. Create account at https://cloud.livekit.io
2. Create a new project
3. Note your:
   - Project URL (wss://your-project.livekit.cloud)
   - API Key
   - API Secret

#### Hindsight Cloud

1. Sign up at https://vectorize.io/hindsight/cloud
2. Create a memory space
3. Note your API endpoint and key

#### Deploy Backend

Use your preferred platform (Fly.io, Railway, AWS, etc.):

```bash
# Example with Fly.io
fly launch
fly secrets set OPENAI_API_KEY=sk-...
fly secrets set LIVEKIT_URL=wss://...
fly secrets set LIVEKIT_API_KEY=...
fly secrets set LIVEKIT_API_SECRET=...
fly secrets set HINDSIGHT_URL=https://...
fly deploy
```

#### Deploy Frontend

Deploy to Vercel, Netlify, or similar:

```bash
cd frontend
npm run build
# Deploy dist/ folder
```

---

## Verification

After installation, verify everything works:

1. **Health Check:**
   ```bash
   curl http://localhost:8080/health
   # Should return: {"status": "healthy", "service": "aware-api"}
   ```

2. **Create Test Session:**
   ```bash
   curl -X POST http://localhost:8080/sessions \
     -H "Content-Type: application/json" \
     -d '{"user_id": "test"}'
   ```

3. **Open Frontend:**
   Navigate to http://localhost:3000 (or :5173 for dev)

4. **Test Voice:**
   Click "Start Session" and speak

---

## Troubleshooting

### Common Issues

**"Connection refused" errors:**
- Ensure all services are running
- Check port conflicts (7880, 8080, 8888, 3000)

**"API key invalid" errors:**
- Verify OPENAI_API_KEY is set correctly
- Check for extra spaces or quotes

**Audio not working:**
- Allow microphone permissions in browser
- Check browser console for errors

**Memory not persisting:**
- Verify Hindsight is running
- Check Hindsight logs: `docker logs hindsight`

### Getting Help

- Check [GitHub Issues](https://github.com/your-repo/issues)
- Review logs: `docker-compose logs -f`
- Enable debug logging in `.env.local`
