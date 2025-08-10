from abc import ABC, abstractmethod
from typing import Optional, List
from uuid import UUID

from app.domain.entities.game import Game, GameStatus, GameType


class GameRepository(ABC):
    """Интерфейс репозитория игр"""
    
    @abstractmethod
    async def create(self, game: Game) -> Game:
        """Создает новую игру"""
        pass
    
    @abstractmethod
    async def get_by_id(self, game_id: UUID) -> Optional[Game]:
        """Получает игру по ID"""
        pass
    
    @abstractmethod
    async def update(self, game: Game) -> Game:
        """Обновляет игру"""
        pass
    
    @abstractmethod
    async def delete(self, game_id: UUID) -> bool:
        """Удаляет игру"""
        pass
    
    @abstractmethod
    async def list_games(self, status: Optional[GameStatus] = None, 
                        game_type: Optional[GameType] = None,
                        limit: int = 100, offset: int = 0) -> List[Game]:
        """Получает список игр с фильтрацией"""
        pass
    
    @abstractmethod
    async def get_games_by_user(self, user_id: UUID) -> List[Game]:
        """Получает игры пользователя"""
        pass
    
    @abstractmethod
    async def get_active_games(self) -> List[Game]:
        """Получает активные игры"""
        pass
    
    @abstractmethod
    async def get_waiting_games(self) -> List[Game]:
        """Получает игры в ожидании"""
        pass 