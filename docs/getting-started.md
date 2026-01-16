# Quick Start Guide

Get Aware running in under 5 minutes.

## Prerequisites

- Docker and Docker Compose
- OpenAI API key

## Quick Start with Docker Compose

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Aware
   ```

2. **Set your API key**
   ```bash
   export OPENAI_API_KEY=your-api-key-here
   ```

3. **Start all services**
   ```bash
   docker-compose up
   ```

4. **Open the application**

   Navigate to http://localhost:3000 in your browser.

5. **Start talking!**

   Enter your name, click "Start Session", and speak to the AI assistant.

## What Happens Next

1. **Voice Agent** - Listens to your voice and understands your intent
2. **Memory System** - Learns your preferences over time
3. **GUI Agent** - Generates dynamic UI components based on your conversation
4. **You** - See real-time visualizations and interact naturally

## Example Conversation

```
You: "I'd like to analyze recent stock market trends for IBM"

Agent: "I'd be happy to help you analyze IBM. What time period
        are you interested in - short term like the past week,
        or longer term like the past few months?"

You: "Let's look at the past 3 months"

Agent: "Great, I'll pull up the 3-month chart. Are you more
        interested in price movement, trading volume, or would
        you like to compare IBM to other tech stocks?"

[GUI updates with IBM stock chart]

You: "Compare it to Microsoft and Google"

[GUI updates with comparison chart and table]
```

## Next Steps

- Read the [Installation Guide](./installation.md) for detailed setup options
- Learn about the [Architecture](./architecture.md)
- Explore [GUI Components](./components.md) available for rendering
