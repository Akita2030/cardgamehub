from abc import ABC, abstractmethod
from typing import Optional, List
from uuid import UUID

from app.domain.entities.user import User


class UserRepository(ABC):
    """Интерфейс репозитория пользователей"""
    
    @abstractmethod
    async def create(self, user: User) -> User:
        """Создает нового пользователя"""
        pass
    
    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Получает пользователя по ID"""
        pass
    
    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[User]:
        """Получает пользователя по имени пользователя"""
        pass
    
    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        """Получает пользователя по email"""
        pass
    
    @abstractmethod
    async def update(self, user: User) -> User:
        """Обновляет пользователя"""
        pass
    
    @abstractmethod
    async def delete(self, user_id: UUID) -> bool:
        """Удаляет пользователя"""
        pass
    
    @abstractmethod
    async def list_users(self, limit: int = 100, offset: int = 0) -> List[User]:
        """Получает список пользователей"""
        pass 