from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.domain.entities.game import Game, GameStatus, GameType, GamePlayer
from app.domain.repositories.game_repository import GameRepository
from app.infrastructure.database.models import GameModel, GamePlayerModel


class SQLAlchemyGameRepository(GameRepository):
    """Реализация репозитория игр с SQLAlchemy"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    def _to_entity(self, model: GameModel) -> Game:
        """Преобразует модель в доменную сущность"""
        players = {}
        for player_model in model.players:
            players[player_model.user_id] = GamePlayer(
                user_id=player_model.user_id,
                username=player_model.username,
                is_ready=player_model.is_ready,
                is_connected=player_model.is_connected,
                joined_at=player_model.joined_at,
                score=player_model.score
            )
        
        return Game(
            id=model.id,
            name=model.name,
            game_type=model.game_type,
            max_players=model.max_players,
            min_players=model.min_players,
            status=model.status,
            created_by=model.created_by,
            created_at=model.created_at,
            started_at=model.started_at,
            finished_at=model.finished_at,
            players=players,
            game_state=model.game_state or {},
            settings=model.settings or {}
        )
    
    def _to_model(self, entity: Game) -> GameModel:
        """Преобразует доменную сущность в модель"""
        return GameModel(
            id=entity.id,
            name=entity.name,
            game_type=entity.game_type,
            max_players=entity.max_players,
            min_players=entity.min_players,
            status=entity.status,
            created_by=entity.created_by,
            created_at=entity.created_at,
            started_at=entity.started_at,
            finished_at=entity.finished_at,
            game_state=entity.game_state,
            settings=entity.settings
        )
    
    async def create(self, game: Game) -> Game:
        """Создает новую игру"""
        model = self._to_model(game)
        self.session.add(model)
        
        # Добавляем игроков
        for player in game.players.values():
            player_model = GamePlayerModel(
                game_id=game.id,
                user_id=player.user_id,
                username=player.username,
                is_ready=player.is_ready,
                is_connected=player.is_connected,
                joined_at=player.joined_at,
                score=player.score
            )
            self.session.add(player_model)
        
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)
    
    async def get_by_id(self, game_id: UUID) -> Optional[Game]:
        """Получает игру по ID"""
        result = await self.session.execute(
            select(GameModel)
            .options(selectinload(GameModel.players))
            .where(GameModel.id == game_id)
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None
    
    async def update(self, game: Game) -> Game:
        """Обновляет игру"""
        result = await self.session.execute(
            select(GameModel)
            .options(selectinload(GameModel.players))
            .where(GameModel.id == game.id)
        )
        model = result.scalar_one_or_none()
        
        if not model:
            raise ValueError("Game not found")
        
        # Обновляем основные поля
        model.name = game.name
        model.game_type = game.game_type
        model.max_players = game.max_players
        model.min_players = game.min_players
        model.status = game.status
        model.started_at = game.started_at
        model.finished_at = game.finished_at
        model.game_state = game.game_state
        model.settings = game.settings
        
        # Обновляем игроков
        current_player_ids = {p.user_id for p in model.players}
        new_player_ids = set(game.players.keys())
        
        # Удаляем игроков, которых больше нет
        for player_model in model.players:
            if player_model.user_id not in new_player_ids:
                await self.session.delete(player_model)
        
        # Добавляем или обновляем игроков
        for player in game.players.values():
            existing_player = next(
                (p for p in model.players if p.user_id == player.user_id), 
                None
            )
            
            if existing_player:
                # Обновляем существующего игрока
                existing_player.username = player.username
                existing_player.is_ready = player.is_ready
                existing_player.is_connected = player.is_connected
                existing_player.score = player.score
            else:
                # Добавляем нового игрока
                player_model = GamePlayerModel(
                    game_id=game.id,
                    user_id=player.user_id,
                    username=player.username,
                    is_ready=player.is_ready,
                    is_connected=player.is_connected,
                    joined_at=player.joined_at,
                    score=player.score
                )
                self.session.add(player_model)
        
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)
    
    async def delete(self, game_id: UUID) -> bool:
        """Удаляет игру"""
        result = await self.session.execute(
            select(GameModel).where(GameModel.id == game_id)
        )
        model = result.scalar_one_or_none()
        
        if not model:
            return False
        
        await self.session.delete(model)
        await self.session.commit()
        return True
    
    async def list_games(self, status: Optional[GameStatus] = None, 
                        game_type: Optional[GameType] = None,
                        limit: int = 100, offset: int = 0) -> List[Game]:
        """Получает список игр с фильтрацией"""
        query = select(GameModel).options(selectinload(GameModel.players))
        
        if status:
            query = query.where(GameModel.status == status)
        
        if game_type:
            query = query.where(GameModel.game_type == game_type)
        
        query = query.limit(limit).offset(offset)
        
        result = await self.session.execute(query)
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
    
    async def get_games_by_user(self, user_id: UUID) -> List[Game]:
        """Получает игры пользователя"""
        result = await self.session.execute(
            select(GameModel)
            .options(selectinload(GameModel.players))
            .join(GamePlayerModel, GameModel.id == GamePlayerModel.game_id)
            .where(GamePlayerModel.user_id == user_id)
        )
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]
    
    async def get_active_games(self) -> List[Game]:
        """Получает активные игры"""
        return await self.list_games(status=GameStatus.ACTIVE)
    
    async def get_waiting_games(self) -> List[Game]:
        """Получает игры в ожидании"""
        return await self.list_games(status=GameStatus.WAITING) 