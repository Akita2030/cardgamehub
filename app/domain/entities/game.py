from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional, Set
from uuid import UUID, uuid4


class GameStatus(Enum):
    """Статусы игры"""
    WAITING = "waiting"
    STARTING = "starting"
    ACTIVE = "active"
    FINISHED = "finished"
    CANCELLED = "cancelled"


class GameType(Enum):
    """Типы игр"""
    UNO = "uno"
    MAFIA = "mafia"
    POKER = "poker"


@dataclass
class GamePlayer:
    """Игрок в игре"""
    user_id: UUID
    username: str
    is_ready: bool = False
    is_connected: bool = True
    joined_at: datetime = None
    score: int = 0
    
    def __post_init__(self):
        if self.joined_at is None:
            self.joined_at = datetime.utcnow()


@dataclass
class Game:
    """Доменная сущность игры"""
    id: UUID
    name: str
    game_type: GameType
    max_players: int
    min_players: int
    status: GameStatus = GameStatus.WAITING
    created_by: UUID = None
    created_at: datetime = None
    started_at: datetime = None
    finished_at: datetime = None
    players: Dict[UUID, GamePlayer] = field(default_factory=dict)
    game_state: Dict = field(default_factory=dict)
    settings: Dict = field(default_factory=dict)
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
    
    @classmethod
    def create(cls, name: str, game_type: GameType, max_players: int, 
               min_players: int, created_by: UUID, settings: Dict = None) -> "Game":
        """Фабричный метод для создания игры"""
        return cls(
            id=uuid4(),
            name=name,
            game_type=game_type,
            max_players=max_players,
            min_players=min_players,
            created_by=created_by,
            settings=settings or {}
        )
    
    def add_player(self, user_id: UUID, username: str) -> bool:
        """Добавляет игрока в игру"""
        if len(self.players) >= self.max_players:
            return False
        
        if user_id in self.players:
            return False
        
        self.players[user_id] = GamePlayer(user_id=user_id, username=username)
        return True
    
    def remove_player(self, user_id: UUID) -> bool:
        """Удаляет игрока из игры"""
        if user_id not in self.players:
            return False
        
        del self.players[user_id]
        return True
    
    def set_player_ready(self, user_id: UUID, is_ready: bool) -> bool:
        """Устанавливает готовность игрока"""
        if user_id not in self.players:
            return False
        
        self.players[user_id].is_ready = is_ready
        return True
    
    def set_player_connected(self, user_id: UUID, is_connected: bool) -> bool:
        """Устанавливает статус подключения игрока"""
        if user_id not in self.players:
            return False
        
        self.players[user_id].is_connected = is_connected
        return True
    
    def can_start(self) -> bool:
        """Проверяет, можно ли начать игру"""
        if len(self.players) < self.min_players:
            return False
        
        if self.status != GameStatus.WAITING:
            return False
        
        # Проверяем, что все игроки готовы
        ready_players = sum(1 for player in self.players.values() if player.is_ready)
        return ready_players == len(self.players)
    
    def start(self) -> bool:
        """Начинает игру"""
        if not self.can_start():
            return False
        
        self.status = GameStatus.STARTING
        self.started_at = datetime.utcnow()
        return True
    
    def activate(self):
        """Активирует игру"""
        self.status = GameStatus.ACTIVE
    
    def finish(self, winner_id: Optional[UUID] = None):
        """Завершает игру"""
        self.status = GameStatus.FINISHED
        self.finished_at = datetime.utcnow()
        if winner_id:
            self.game_state["winner_id"] = str(winner_id)
    
    def cancel(self):
        """Отменяет игру"""
        self.status = GameStatus.CANCELLED
        self.finished_at = datetime.utcnow()
    
    @property
    def player_count(self) -> int:
        """Количество игроков"""
        return len(self.players)
    
    @property
    def ready_player_count(self) -> int:
        """Количество готовых игроков"""
        return sum(1 for player in self.players.values() if player.is_ready) 