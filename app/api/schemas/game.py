from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel

from app.domain.entities.game import GameStatus, GameType


class GamePlayerResponse(BaseModel):
    """Схема ответа с данными игрока"""
    user_id: str
    username: str
    is_ready: bool
    is_connected: bool
    joined_at: str
    score: int


class CreateGameRequest(BaseModel):
    """Схема для создания игры"""
    name: str
    game_type: GameType
    max_players: int
    min_players: int
    settings: Optional[Dict] = None


class GameResponse(BaseModel):
    """Схема ответа с данными игры"""
    id: str
    name: str
    game_type: GameType
    max_players: int
    min_players: int
    status: GameStatus
    created_by: str
    created_at: str
    started_at: Optional[str] = None
    finished_at: Optional[str] = None
    players: Dict[str, GamePlayerResponse]
    game_state: Dict
    settings: Dict
    player_count: int
    ready_player_count: int


class JoinGameRequest(BaseModel):
    """Схема для присоединения к игре"""
    game_id: str


class LeaveGameRequest(BaseModel):
    """Схема для выхода из игры"""
    game_id: str


class SetReadyRequest(BaseModel):
    """Схема для установки готовности"""
    game_id: str
    is_ready: bool


class StartGameRequest(BaseModel):
    """Схема для начала игры"""
    game_id: str


class GameListResponse(BaseModel):
    """Схема ответа со списком игр"""
    games: List[GameResponse]
    total: int
    limit: int
    offset: int


class GameUpdateRequest(BaseModel):
    """Схема для обновления игры"""
    name: Optional[str] = None
    settings: Optional[Dict] = None 