from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class ChatMessage:
    """Сообщение в чате"""
    id: UUID
    game_id: UUID
    user_id: UUID
    username: str
    content: str
    message_type: str = "text"  # text, system, game_event
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
    
    @classmethod
    def create(cls, game_id: UUID, user_id: UUID, username: str, 
               content: str, message_type: str = "text") -> "ChatMessage":
        """Фабричный метод для создания сообщения"""
        return cls(
            id=uuid4(),
            game_id=game_id,
            user_id=user_id,
            username=username,
            content=content,
            message_type=message_type
        ) 