from typing import List, Optional
from uuid import UUID

from app.domain.entities.game import Game, GameType, GameStatus
from app.domain.entities.user import User
from app.domain.repositories.game_repository import GameRepository
from app.domain.repositories.user_repository import UserRepository


class CreateGameUseCase:
    """Use case для создания игры"""
    
    def __init__(self, game_repository: GameRepository, user_repository: UserRepository):
        self.game_repository = game_repository
        self.user_repository = user_repository
    
    async def execute(self, name: str, game_type: GameType, max_players: int, 
                     min_players: int, created_by: UUID, settings: dict = None) -> Game:
        """Создает новую игру"""
        # Проверяем, что создатель существует
        creator = await self.user_repository.get_by_id(created_by)
        if not creator:
            raise ValueError("User not found")
        
        # Создаем игру
        game = Game.create(
            name=name,
            game_type=game_type,
            max_players=max_players,
            min_players=min_players,
            created_by=created_by,
            settings=settings or {}
        )
        
        # Добавляем создателя как первого игрока
        game.add_player(created_by, creator.username)
        
        # Сохраняем в базу
        return await self.game_repository.create(game)


class JoinGameUseCase:
    """Use case для присоединения к игре"""
    
    def __init__(self, game_repository: GameRepository, user_repository: UserRepository):
        self.game_repository = game_repository
        self.user_repository = user_repository
    
    async def execute(self, game_id: UUID, user_id: UUID) -> Game:
        """Присоединяет пользователя к игре"""
        # Получаем игру
        game = await self.game_repository.get_by_id(game_id)
        if not game:
            raise ValueError("Game not found")
        
        # Проверяем статус игры
        if game.status != GameStatus.WAITING:
            raise ValueError("Game is not accepting players")
        
        # Получаем пользователя
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        # Добавляем игрока
        if not game.add_player(user_id, user.username):
            raise ValueError("Cannot join game")
        
        # Сохраняем изменения
        return await self.game_repository.update(game)


class LeaveGameUseCase:
    """Use case для выхода из игры"""
    
    def __init__(self, game_repository: GameRepository):
        self.game_repository = game_repository
    
    async def execute(self, game_id: UUID, user_id: UUID) -> Game:
        """Удаляет пользователя из игры"""
        # Получаем игру
        game = await self.game_repository.get_by_id(game_id)
        if not game:
            raise ValueError("Game not found")
        
        # Удаляем игрока
        if not game.remove_player(user_id):
            raise ValueError("Player not in game")
        
        # Если игра пустая, отменяем её
        if len(game.players) == 0:
            game.cancel()
        
        # Сохраняем изменения
        return await self.game_repository.update(game)


class StartGameUseCase:
    """Use case для начала игры"""
    
    def __init__(self, game_repository: GameRepository):
        self.game_repository = game_repository
    
    async def execute(self, game_id: UUID, user_id: UUID) -> Game:
        """Начинает игру"""
        # Получаем игру
        game = await self.game_repository.get_by_id(game_id)
        if not game:
            raise ValueError("Game not found")
        
        # Проверяем права
        if game.created_by != user_id:
            raise ValueError("Only game creator can start the game")
        
        # Начинаем игру
        if not game.start():
            raise ValueError("Cannot start game")
        
        # Сохраняем изменения
        return await self.game_repository.update(game)


class SetPlayerReadyUseCase:
    """Use case для установки готовности игрока"""
    
    def __init__(self, game_repository: GameRepository):
        self.game_repository = game_repository
    
    async def execute(self, game_id: UUID, user_id: UUID, is_ready: bool) -> Game:
        """Устанавливает готовность игрока"""
        # Получаем игру
        game = await self.game_repository.get_by_id(game_id)
        if not game:
            raise ValueError("Game not found")
        
        # Устанавливаем готовность
        if not game.set_player_ready(user_id, is_ready):
            raise ValueError("Player not in game")
        
        # Сохраняем изменения
        return await self.game_repository.update(game)


class ListGamesUseCase:
    """Use case для получения списка игр"""
    
    def __init__(self, game_repository: GameRepository):
        self.game_repository = game_repository
    
    async def execute(self, status: Optional[GameStatus] = None, 
                     game_type: Optional[GameType] = None,
                     limit: int = 100, offset: int = 0) -> List[Game]:
        """Получает список игр"""
        return await self.game_repository.list_games(
            status=status,
            game_type=game_type,
            limit=limit,
            offset=offset
        ) 