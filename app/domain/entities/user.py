from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class User:
    """Доменная сущность пользователя"""
    id: UUID
    username: str
    email: str
    hashed_password: str
    is_active: bool = True
    is_verified: bool = False
    created_at: datetime = None
    updated_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.updated_at is None:
            self.updated_at = datetime.utcnow()
    
    @classmethod
    def create(cls, username: str, email: str, hashed_password: str) -> "User":
        """Фабричный метод для создания пользователя"""
        return cls(
            id=uuid4(),
            username=username,
            email=email,
            hashed_password=hashed_password
        )
    
    def update_last_seen(self):
        """Обновляет время последней активности"""
        self.updated_at = datetime.utcnow()
    
    def deactivate(self):
        """Деактивирует пользователя"""
        self.is_active = False
        self.updated_at = datetime.utcnow()
    
    def verify(self):
        """Подтверждает email пользователя"""
        self.is_verified = True
        self.updated_at = datetime.utcnow() 