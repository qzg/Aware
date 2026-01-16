"""Main entry point for the Aware agent server.

This server manages voice and GUI agents that join user rooms
to provide a voice-first AI interface.
"""

import asyncio
import json
import logging
import os
import sys

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import AgentSession, AutoSubscribe, JobContext, WorkerOptions, cli
from livekit.agents.voice import AgentVoice
from livekit.plugins import silero, noise_cancellation

from config import get_config
from services.memory import MemoryService, UserTaskMemory
from services.room_manager import RoomManager
from agents.voice_agent import VoiceAgent
from agents.voice_agent_v2 import EnhancedVoiceAgent
from agents.gui_agent import GUIAgent

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Global services
config = get_config()
memory_service = MemoryService(hindsight_url=config.hindsight.url)
room_manager = RoomManager(
    livekit_url=config.livekit.url,
    api_key=config.livekit.api_key,
    api_secret=config.livekit.api_secret,
)


async def entrypoint(ctx: JobContext):
    """
    Entry point for each agent job.

    When a user joins a room, this function is called to set up
    the voice and GUI agents for that session.
    """
    logger.info(f"Agent job started for room: {ctx.room.name}")

    # Extract user and task info from room name
    # Format: aware-{user_id}-{task_id}
    parts = ctx.room.name.split("-")
    if len(parts) >= 3:
        user_id = parts[1]
        task_id = parts[2]
    else:
        user_id = "unknown"
        task_id = "default"

    # Create memory context for this user/task
    memory_ctx = UserTaskMemory(user_id=user_id, task_id=task_id)

    # Initialize agents
    # Use enhanced voice agent with dynamic GUI capabilities
    enhanced_agent = EnhancedVoiceAgent(
        memory_service=memory_service,
        memory_ctx=memory_ctx,
        room=ctx.room,
        openai_api_key=os.getenv("OPENAI_API_KEY"),
    )

    # Legacy agents for backward compatibility
    voice_agent = VoiceAgent(
        memory_service=memory_service,
        memory_ctx=memory_ctx,
        room=ctx.room,
    )
    gui_agent = GUIAgent(room=ctx.room)

    # Set up data channel listener for inter-agent communication
    @ctx.room.on("data_received")
    def on_data_received(data: rtc.DataPacket):
        try:
            message = json.loads(data.data.decode("utf-8"))
            logger.debug(f"Data received: {message.get('type', 'unknown')}")

            # Route messages to appropriate agent
            if message.get("type") == "ui_action":
                # Handle UI actions from dynamic GUI (e.g., card clicks in solitaire)
                asyncio.create_task(
                    handle_ui_action(message, enhanced_agent)
                )
            elif message.get("target") == "gui_agent":
                asyncio.create_task(gui_agent.on_data_received(message))
            elif message.get("type") == "user_input":
                # Handle user input from GUI
                asyncio.create_task(handle_user_input(message, voice_agent))
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse data: {e}")

    # Wait for a user to join
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    # Find the user participant
    user_participant = None
    for participant in ctx.room.remote_participants.values():
        if participant.identity.startswith("user-"):
            user_participant = participant
            break

    if not user_participant:
        logger.warning("No user participant found, waiting...")
        # Wait for user to join
        participant_connected = asyncio.Event()

        @ctx.room.on("participant_connected")
        def on_participant_connected(participant: rtc.RemoteParticipant):
            if participant.identity.startswith("user-"):
                nonlocal user_participant
                user_participant = participant
                participant_connected.set()

        try:
            await asyncio.wait_for(participant_connected.wait(), timeout=60)
        except asyncio.TimeoutError:
            logger.error("Timeout waiting for user to join")
            return

    logger.info(f"User connected: {user_participant.identity}")

    # Create the agent session with voice pipeline
    try:
        session = AgentSession(
            # Speech-to-text configuration
            stt="deepgram/nova-3",
            # LLM configuration
            llm="openai/gpt-4o-mini",
            # Text-to-speech configuration
            tts="cartesia/sonic-2",
            # Voice activity detection
            vad=silero.VAD.load(),
        )

        # Start the voice session
        await session.start(
            room=ctx.room,
            agent=voice_agent,
            participant=user_participant,
        )

        logger.info("Agent session started successfully")

        # Send initial GUI state
        await gui_agent.on_data_received({
            "payload": {
                "type": "agent_status",
                "agent": "voice",
                "status": "ready",
                "message": "Ready to assist",
            }
        })

    except Exception as e:
        logger.error(f"Failed to start agent session: {e}")
        raise


async def handle_user_input(message: dict, voice_agent: VoiceAgent):
    """Handle user input received from GUI."""
    input_value = message.get("value")
    input_id = message.get("input_id")

    if input_value:
        logger.info(f"Received user input: {input_value}")
        # Process the input through the voice agent
        # This would be integrated into the conversation flow


async def handle_ui_action(message: dict, enhanced_agent: EnhancedVoiceAgent):
    """Handle UI action from dynamic GUI (e.g., card clicks in solitaire)."""
    action = message.get("action")
    data = message.get("data")

    if action:
        logger.info(f"Handling UI action: {action}")
        try:
            await enhanced_agent.handle_ui_action(action, data)
        except Exception as e:
            logger.error(f"Failed to handle UI action: {e}")


def main():
    """Main function to run the agent server."""
    # Verify required environment variables
    required_vars = ["LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET"]
    missing = [var for var in required_vars if not os.getenv(var)]

    if missing and not os.getenv("LIVEKIT_API_KEY", "devkey") == "devkey":
        logger.error(f"Missing required environment variables: {missing}")
        sys.exit(1)

    # Run the agent CLI
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            # Worker can handle multiple concurrent jobs
            num_idle_processes=2,
        ),
    )


if __name__ == "__main__":
    main()
