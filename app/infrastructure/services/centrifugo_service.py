import json
import hmac
import hashlib
import time
from typing import Dict, Any, Optional
import httpx

from app.core.config import settings


class CentrifugoService:
    """Сервис для работы с Centrifugo"""
    
    def __init__(self):
        self.api_url = settings.centrifugo_url
        self.api_key = settings.CENTRIFUGO_API_KEY
    
    def _generate_token(self, user_id: str, exp: Optional[int] = None) -> str:
        """Генерирует токен для пользователя"""
        if exp is None:
            exp = int(time.time()) + 3600  # 1 час
        
        token_data = {
            "sub": user_id,
            "exp": exp
        }
        
        token = hmac.new(
            self.api_key.encode(),
            json.dumps(token_data).encode(),
            hashlib.sha256
        ).hexdigest()
        
        return token
    
    async def publish(self, channel: str, data: Dict[str, Any]) -> bool:
        """Публикует сообщение в канал"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.api_url}/api/publish",
                headers={
                    "Authorization": f"apikey {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "channel": channel,
                    "data": data
                }
            )
            return response.status_code == 200
    
    async def broadcast(self, channels: list, data: Dict[str, Any]) -> bool:
        """Отправляет сообщение в несколько каналов"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.api_url}/api/broadcast",
                headers={
                    "Authorization": f"apikey {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "channels": channels,
                    "data": data
                }
            )
            return response.status_code == 200
    
    async def subscribe_user(self, user_id: str, channel: str) -> bool:
        """Подписывает пользователя на канал"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.api_url}/api/subscribe",
                headers={
                    "Authorization": f"apikey {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "user": user_id,
                    "channel": channel
                }
            )
            return response.status_code == 200
    
    async def unsubscribe_user(self, user_id: str, channel: str) -> bool:
        """Отписывает пользователя от канала"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.api_url}/api/unsubscribe",
                headers={
                    "Authorization": f"apikey {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "user": user_id,
                    "channel": channel
                }
            )
            return response.status_code == 200
    
    def get_connection_token(self, user_id: str) -> str:
        """Получает токен для подключения к Centrifugo"""
        return self._generate_token(user_id)
    
    async def send_game_update(self, game_id: str, data: Dict[str, Any]) -> bool:
        """Отправляет обновление игры"""
        return await self.publish(f"game:{game_id}", data)
    
    async def send_chat_message(self, game_id: str, message: Dict[str, Any]) -> bool:
        """Отправляет сообщение в чат игры"""
        return await self.publish(f"chat:{game_id}", message)
    
    async def notify_player_joined(self, game_id: str, player_data: Dict[str, Any]) -> bool:
        """Уведомляет о присоединении игрока"""
        return await self.publish(f"game:{game_id}", {
            "type": "player_joined",
            "data": player_data
        })
    
    async def notify_player_left(self, game_id: str, player_id: str) -> bool:
        """Уведомляет о выходе игрока"""
        return await self.publish(f"game:{game_id}", {
            "type": "player_left",
            "data": {"player_id": player_id}
        })
    
    async def notify_game_started(self, game_id: str) -> bool:
        """Уведомляет о начале игры"""
        return await self.publish(f"game:{game_id}", {
            "type": "game_started"
        })
    
    async def notify_game_finished(self, game_id: str, winner_id: Optional[str] = None) -> bool:
        """Уведомляет о завершении игры"""
        data = {"type": "game_finished"}
        if winner_id:
            data["data"] = {"winner_id": winner_id}
        return await self.publish(f"game:{game_id}", data) 