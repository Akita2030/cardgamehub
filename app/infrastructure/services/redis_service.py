import json
from typing import Optional, Any, Dict, List
import redis.asyncio as redis

from app.core.config import settings


class RedisService:
    """Сервис для работы с Redis"""
    
    def __init__(self):
        self.redis = redis.from_url(settings.redis_url, decode_responses=True)
    
    async def set(self, key: str, value: Any, expire: Optional[int] = None) -> bool:
        """Устанавливает значение в Redis"""
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            await self.redis.set(key, value, ex=expire)
            return True
        except Exception:
            return False
    
    async def get(self, key: str) -> Optional[str]:
        """Получает значение из Redis"""
        try:
            return await self.redis.get(key)
        except Exception:
            return None
    
    async def get_json(self, key: str) -> Optional[Dict]:
        """Получает JSON значение из Redis"""
        try:
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception:
            return None
    
    async def delete(self, key: str) -> bool:
        """Удаляет ключ из Redis"""
        try:
            await self.redis.delete(key)
            return True
        except Exception:
            return False
    
    async def exists(self, key: str) -> bool:
        """Проверяет существование ключа"""
        try:
            return bool(await self.redis.exists(key))
        except Exception:
            return False
    
    async def expire(self, key: str, seconds: int) -> bool:
        """Устанавливает время жизни ключа"""
        try:
            return bool(await self.redis.expire(key, seconds))
        except Exception:
            return False
    
    async def set_hash(self, key: str, mapping: Dict[str, Any]) -> bool:
        """Устанавливает хеш в Redis"""
        try:
            await self.redis.hset(key, mapping=mapping)
            return True
        except Exception:
            return False
    
    async def get_hash(self, key: str) -> Optional[Dict[str, str]]:
        """Получает хеш из Redis"""
        try:
            return await self.redis.hgetall(key)
        except Exception:
            return None
    
    async def add_to_set(self, key: str, *values) -> bool:
        """Добавляет значения в множество"""
        try:
            await self.redis.sadd(key, *values)
            return True
        except Exception:
            return False
    
    async def remove_from_set(self, key: str, *values) -> bool:
        """Удаляет значения из множества"""
        try:
            await self.redis.srem(key, *values)
            return True
        except Exception:
            return False
    
    async def get_set_members(self, key: str) -> List[str]:
        """Получает все элементы множества"""
        try:
            return await self.redis.smembers(key)
        except Exception:
            return []
    
    async def is_member(self, key: str, value: str) -> bool:
        """Проверяет, является ли значение элементом множества"""
        try:
            return bool(await self.redis.sismember(key, value))
        except Exception:
            return False
    
    # Специфичные методы для игр
    async def set_game_state(self, game_id: str, state: Dict[str, Any]) -> bool:
        """Сохраняет состояние игры"""
        return await self.set(f"game_state:{game_id}", state, expire=3600)
    
    async def get_game_state(self, game_id: str) -> Optional[Dict[str, Any]]:
        """Получает состояние игры"""
        return await self.get_json(f"game_state:{game_id}")
    
    async def add_player_to_game(self, game_id: str, player_id: str) -> bool:
        """Добавляет игрока в игру"""
        return await self.add_to_set(f"game_players:{game_id}", player_id)
    
    async def remove_player_from_game(self, game_id: str, player_id: str) -> bool:
        """Удаляет игрока из игры"""
        return await self.remove_from_set(f"game_players:{game_id}", player_id)
    
    async def get_game_players(self, game_id: str) -> List[str]:
        """Получает список игроков в игре"""
        return await self.get_set_members(f"game_players:{game_id}")
    
    async def set_user_session(self, user_id: str, session_data: Dict[str, Any]) -> bool:
        """Сохраняет сессию пользователя"""
        return await self.set(f"user_session:{user_id}", session_data, expire=1800)
    
    async def get_user_session(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Получает сессию пользователя"""
        return await self.get_json(f"user_session:{user_id}")
    
    async def delete_user_session(self, user_id: str) -> bool:
        """Удаляет сессию пользователя"""
        return await self.delete(f"user_session:{user_id}")
    
    async def close(self):
        """Закрывает соединение с Redis"""
        await self.redis.close() 