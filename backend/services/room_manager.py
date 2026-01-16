"""Multi-user room management for Aware."""

import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from livekit import api

logger = logging.getLogger(__name__)


@dataclass
class UserSession:
    """Represents an active user session."""
    user_id: str
    room_name: str
    task_id: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    task_description: Optional[str] = None


class RoomManager:
    """Manages LiveKit rooms for multi-user sessions."""

    def __init__(
        self,
        livekit_url: str,
        api_key: str,
        api_secret: str,
    ):
        self.livekit_url = livekit_url
        self.api_key = api_key
        self.api_secret = api_secret
        self._sessions: dict[str, UserSession] = {}  # room_name -> session
        self._user_rooms: dict[str, list[str]] = {}  # user_id -> [room_names]

    def _get_room_service(self) -> api.RoomServiceClient:
        """Get a LiveKit room service client."""
        return api.RoomServiceClient(
            self.livekit_url.replace("ws://", "http://").replace("wss://", "https://"),
            self.api_key,
            self.api_secret,
        )

    def _get_token(
        self,
        room_name: str,
        participant_identity: str,
        participant_name: Optional[str] = None,
        is_agent: bool = False,
    ) -> str:
        """Generate an access token for a participant."""
        token = api.AccessToken(self.api_key, self.api_secret)
        token.with_identity(participant_identity)
        if participant_name:
            token.with_name(participant_name)

        # Grant permissions based on participant type
        grant = api.VideoGrants(
            room_join=True,
            room=room_name,
            can_publish=True,
            can_subscribe=True,
            can_publish_data=True,
        )

        if is_agent:
            # Agents get additional permissions
            grant.room_admin = True
            grant.hidden = False

        token.with_grants(grant)
        return token.to_jwt()

    async def create_user_session(
        self,
        user_id: str,
        task_description: Optional[str] = None,
    ) -> tuple[str, str, str]:
        """
        Create a new session for a user with a unique room.

        Args:
            user_id: The user's identifier
            task_description: Optional description of the task

        Returns:
            Tuple of (room_name, task_id, user_token)
        """
        task_id = str(uuid.uuid4())[:8]
        room_name = f"aware-{user_id}-{task_id}"

        # Create the session
        session = UserSession(
            user_id=user_id,
            room_name=room_name,
            task_id=task_id,
            task_description=task_description,
        )
        self._sessions[room_name] = session

        # Track rooms per user
        if user_id not in self._user_rooms:
            self._user_rooms[user_id] = []
        self._user_rooms[user_id].append(room_name)

        # Generate user token
        user_token = self._get_token(
            room_name=room_name,
            participant_identity=f"user-{user_id}",
            participant_name=f"User {user_id}",
            is_agent=False,
        )

        logger.info(f"Created session for user {user_id}: room={room_name}, task={task_id}")
        return room_name, task_id, user_token

    def get_agent_token(
        self,
        room_name: str,
        agent_type: str,
    ) -> str:
        """
        Generate a token for an agent to join a room.

        Args:
            room_name: The room to join
            agent_type: Type of agent (voice, gui, etc.)

        Returns:
            Access token for the agent
        """
        return self._get_token(
            room_name=room_name,
            participant_identity=f"agent-{agent_type}-{room_name}",
            participant_name=f"{agent_type.title()} Agent",
            is_agent=True,
        )

    def get_session(self, room_name: str) -> Optional[UserSession]:
        """Get session info for a room."""
        return self._sessions.get(room_name)

    def get_user_sessions(self, user_id: str) -> list[UserSession]:
        """Get all active sessions for a user."""
        room_names = self._user_rooms.get(user_id, [])
        return [self._sessions[r] for r in room_names if r in self._sessions]

    async def end_session(self, room_name: str) -> bool:
        """
        End a user session and clean up the room.

        Args:
            room_name: The room to end

        Returns:
            True if successful
        """
        session = self._sessions.pop(room_name, None)
        if not session:
            return False

        # Remove from user's room list
        if session.user_id in self._user_rooms:
            self._user_rooms[session.user_id] = [
                r for r in self._user_rooms[session.user_id] if r != room_name
            ]

        # Delete the room from LiveKit
        try:
            room_service = self._get_room_service()
            await room_service.delete_room(api.DeleteRoomRequest(room=room_name))
            logger.info(f"Ended session and deleted room: {room_name}")
        except Exception as e:
            logger.warning(f"Failed to delete room {room_name}: {e}")

        return True

    async def list_active_rooms(self) -> list[str]:
        """List all active room names."""
        try:
            room_service = self._get_room_service()
            response = await room_service.list_rooms(api.ListRoomsRequest())
            return [room.name for room in response.rooms]
        except Exception as e:
            logger.error(f"Failed to list rooms: {e}")
            return list(self._sessions.keys())
