from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas.game import (
    CreateGameRequest, GameResponse, JoinGameRequest, LeaveGameRequest,
    SetReadyRequest, StartGameRequest, GameListResponse, GamePlayerResponse
)
from app.application.use_cases.game_use_cases import (
    CreateGameUseCase, JoinGameUseCase, LeaveGameUseCase, StartGameUseCase,
    SetPlayerReadyUseCase, ListGamesUseCase
)
from app.domain.entities.game import GameStatus, GameType
from app.domain.services.auth_service import AuthService
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.user_repository_impl import SQLAlchemyUserRepository
from app.infrastructure.repositories.game_repository_impl import SQLAlchemyGameRepository

router = APIRouter(prefix="/games", tags=["Games"])

# Временные тестовые данные
DEMO_GAMES = [
    {
        "id": "550e8400-e29b-41d4-a716-446655440001",
        "name": "UNO Party",
        "game_type": GameType.UNO,
        "max_players": 8,
        "min_players": 2,
        "status": GameStatus.WAITING,
        "created_by": "user-123",
        "created_at": "2025-08-10T12:00:00",
        "started_at": None,
        "finished_at": None,
        "players": {
            "user-123": {
                "user_id": "user-123",
                "username": "Player1",
                "is_ready": True,
                "is_connected": True,
                "joined_at": "2025-08-10T12:00:00",
                "score": 0
            },
            "user-456": {
                "user_id": "user-456", 
                "username": "Player2",
                "is_ready": False,
                "is_connected": True,
                "joined_at": "2025-08-10T12:05:00",
                "score": 0
            }
        },
        "game_state": {},
        "settings": {"time_limit": 300},
        "player_count": 2,
        "ready_player_count": 1
    },
    {
        "id": "550e8400-e29b-41d4-a716-446655440002",
        "name": "Mafia Night",
        "game_type": GameType.MAFIA,
        "max_players": 12,
        "min_players": 6,
        "status": GameStatus.ACTIVE,
        "created_by": "user-789",
        "created_at": "2025-08-10T11:30:00",
        "started_at": "2025-08-10T11:45:00",
        "finished_at": None,
        "players": {
            "user-789": {
                "user_id": "user-789",
                "username": "MafiaBoss",
                "is_ready": True,
                "is_connected": True,
                "joined_at": "2025-08-10T11:30:00",
                "score": 150
            },
            "user-101": {
                "user_id": "user-101",
                "username": "Detective",
                "is_ready": True,
                "is_connected": True,
                "joined_at": "2025-08-10T11:32:00",
                "score": 120
            },
            "user-102": {
                "user_id": "user-102",
                "username": "Citizen",
                "is_ready": True,
                "is_connected": False,
                "joined_at": "2025-08-10T11:33:00",
                "score": 80
            }
        },
        "game_state": {"round": 3, "phase": "night"},
        "settings": {"roles": ["mafia", "detective", "doctor", "citizen"]},
        "player_count": 3,
        "ready_player_count": 3
    }
]


async def get_current_user(
    authorization: str = Header(alias="Authorization", default=None),
    user_repo: SQLAlchemyUserRepository = Depends(lambda db: SQLAlchemyUserRepository(db)),
    auth_service: AuthService = Depends(lambda: AuthService())
) -> str:
    """Получает текущего пользователя из токена (демо версия)"""
    # Для демонстрации возвращаем тестового пользователя
    if not authorization or not authorization.startswith("Bearer "):
        return "demo-user-123"
    
    token = authorization.replace("Bearer ", "")
    # В реальной версии здесь была бы проверка токена
    return "demo-user-123"


async def get_user_repository(db: AsyncSession = Depends(get_db)) -> SQLAlchemyUserRepository:
    """Dependency для получения репозитория пользователей"""
    return SQLAlchemyUserRepository(db)


async def get_game_repository(db: AsyncSession = Depends(get_db)) -> SQLAlchemyGameRepository:
    """Dependency для получения репозитория игр"""
    return SQLAlchemyGameRepository(db)


def _game_to_response(game) -> GameResponse:
    """Преобразует игру в ответ API"""
    if isinstance(game, dict):
        # Для демо данных
        players = {}
        for user_id, player in game["players"].items():
            players[str(user_id)] = GamePlayerResponse(
                user_id=str(player["user_id"]),
                username=player["username"],
                is_ready=player["is_ready"],
                is_connected=player["is_connected"],
                joined_at=player["joined_at"],
                score=player["score"]
            )
        
        return GameResponse(
            id=str(game["id"]),
            name=game["name"],
            game_type=game["game_type"],
            max_players=game["max_players"],
            min_players=game["min_players"],
            status=game["status"],
            created_by=str(game["created_by"]),
            created_at=game["created_at"],
            started_at=game["started_at"],
            finished_at=game["finished_at"],
            players=players,
            game_state=game["game_state"],
            settings=game["settings"],
            player_count=game["player_count"],
            ready_player_count=game["ready_player_count"]
        )
    else:
        # Для реальных данных из базы
        players = {}
        for user_id, player in game.players.items():
            players[str(user_id)] = GamePlayerResponse(
                user_id=str(player.user_id),
                username=player.username,
                is_ready=player.is_ready,
                is_connected=player.is_connected,
                joined_at=player.joined_at.isoformat(),
                score=player.score
            )
        
        return GameResponse(
            id=str(game.id),
            name=game.name,
            game_type=game.game_type,
            max_players=game.max_players,
            min_players=game.min_players,
            status=game.status,
            created_by=str(game.created_by),
            created_at=game.created_at.isoformat(),
            started_at=game.started_at.isoformat() if game.started_at else None,
            finished_at=game.finished_at.isoformat() if game.finished_at else None,
            players=players,
            game_state=game.game_state,
            settings=game.settings,
            player_count=game.player_count,
            ready_player_count=game.ready_player_count
        )


@router.post("/", response_model=GameResponse)
async def create_game(
    request: CreateGameRequest,
    current_user_id: str = Depends(get_current_user),
    user_repo: SQLAlchemyUserRepository = Depends(get_user_repository),
    game_repo: SQLAlchemyGameRepository = Depends(get_game_repository)
):
    """Создает новую игру (демо версия)"""
    # Для демонстрации возвращаем тестовую игру
    new_game = {
        "id": "550e8400-e29b-41d4-a716-446655440003",
        "name": request.name,
        "game_type": request.game_type,
        "max_players": request.max_players,
        "min_players": request.min_players,
        "status": GameStatus.WAITING,
        "created_by": current_user_id,
        "created_at": "2025-08-10T18:30:00",
        "started_at": None,
        "finished_at": None,
        "players": {
            current_user_id: {
                "user_id": current_user_id,
                "username": f"Player_{current_user_id[-3:]}",
                "is_ready": True,
                "is_connected": True,
                "joined_at": "2025-08-10T18:30:00",
                "score": 0
            }
        },
        "game_state": {},
        "settings": request.settings or {},
        "player_count": 1,
        "ready_player_count": 1
    }
    
    return _game_to_response(new_game)


@router.get("/", response_model=GameListResponse)
async def list_games(
    status: Optional[GameStatus] = Query(None),
    game_type: Optional[GameType] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    game_repo: SQLAlchemyGameRepository = Depends(get_game_repository)
):
    """Получает список игр (демо версия)"""
    # Фильтруем демо данные
    filtered_games = DEMO_GAMES
    
    if status:
        filtered_games = [g for g in filtered_games if g["status"] == status]
    
    if game_type:
        filtered_games = [g for g in filtered_games if g["game_type"] == game_type]
    
    # Применяем пагинацию
    paginated_games = filtered_games[offset:offset + limit]
    
    return GameListResponse(
        games=[_game_to_response(game) for game in paginated_games],
        total=len(filtered_games),
        limit=limit,
        offset=offset
    )


@router.get("/{game_id}", response_model=GameResponse)
async def get_game(
    game_id: str,
    game_repo: SQLAlchemyGameRepository = Depends(get_game_repository)
):
    """Получает игру по ID (демо версия)"""
    # Ищем игру в демо данных
    for game in DEMO_GAMES:
        if game["id"] == game_id:
            return _game_to_response(game)
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Game not found"
    )


@router.post("/{game_id}/join", response_model=GameResponse)
async def join_game(
    game_id: str,
    current_user_id: str = Depends(get_current_user),
    user_repo: SQLAlchemyUserRepository = Depends(get_user_repository),
    game_repo: SQLAlchemyGameRepository = Depends(get_game_repository)
):
    """Присоединяется к игре (демо версия)"""
    # Ищем игру в демо данных
    for game in DEMO_GAMES:
        if game["id"] == game_id:
            if current_user_id not in game["players"]:
                game["players"][current_user_id] = {
                    "user_id": current_user_id,
                    "username": f"Player_{current_user_id[-3:]}",
                    "is_ready": False,
                    "is_connected": True,
                    "joined_at": "2025-08-10T18:35:00",
                    "score": 0
                }
                game["player_count"] += 1
            return _game_to_response(game)
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Game not found"
    )


@router.post("/{game_id}/leave", response_model=GameResponse)
async def leave_game(
    game_id: str,
    current_user_id: str = Depends(get_current_user),
    game_repo: SQLAlchemyGameRepository = Depends(get_game_repository)
):
    """Выходит из игры (демо версия)"""
    # Ищем игру в демо данных
    for game in DEMO_GAMES:
        if game["id"] == game_id:
            if current_user_id in game["players"]:
                del game["players"][current_user_id]
                game["player_count"] -= 1
                if game["players"][current_user_id]["is_ready"]:
                    game["ready_player_count"] -= 1
            return _game_to_response(game)
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Game not found"
    )


@router.post("/{game_id}/ready", response_model=GameResponse)
async def set_player_ready(
    game_id: str,
    request: SetReadyRequest,
    current_user_id: str = Depends(get_current_user),
    game_repo: SQLAlchemyGameRepository = Depends(get_game_repository)
):
    """Устанавливает готовность игрока (демо версия)"""
    # Ищем игру в демо данных
    for game in DEMO_GAMES:
        if game["id"] == game_id:
            if current_user_id in game["players"]:
                was_ready = game["players"][current_user_id]["is_ready"]
                game["players"][current_user_id]["is_ready"] = request.is_ready
                
                if request.is_ready and not was_ready:
                    game["ready_player_count"] += 1
                elif not request.is_ready and was_ready:
                    game["ready_player_count"] -= 1
                    
            return _game_to_response(game)
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Game not found"
    )


@router.post("/{game_id}/start", response_model=GameResponse)
async def start_game(
    game_id: str,
    current_user_id: str = Depends(get_current_user),
    game_repo: SQLAlchemyGameRepository = Depends(get_game_repository)
):
    """Начинает игру (демо версия)"""
    # Ищем игру в демо данных
    for game in DEMO_GAMES:
        if game["id"] == game_id:
            if game["status"] == GameStatus.WAITING:
                game["status"] = GameStatus.ACTIVE
                game["started_at"] = "2025-08-10T18:40:00"
            return _game_to_response(game)
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Game not found"
    ) 