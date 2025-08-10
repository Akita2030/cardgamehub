from typing import Dict, Any
from app.infrastructure.celery.celery_app import celery_app
from app.infrastructure.services.centrifugo_service import CentrifugoService


@celery_app.task
def send_game_notification(game_id: str, notification_type: str, data: Dict[str, Any] = None):
    """Отправляет уведомление об игре через Centrifugo"""
    try:
        centrifugo = CentrifugoService()
        
        if notification_type == "game_started":
            centrifugo.notify_game_started(game_id)
        elif notification_type == "game_finished":
            winner_id = data.get("winner_id") if data else None
            centrifugo.notify_game_finished(game_id, winner_id)
        elif notification_type == "player_joined":
            centrifugo.notify_player_joined(game_id, data or {})
        elif notification_type == "player_left":
            player_id = data.get("player_id") if data else None
            if player_id:
                centrifugo.notify_player_left(game_id, player_id)
        
        return {"status": "success", "game_id": game_id, "type": notification_type}
    except Exception as e:
        return {"status": "error", "error": str(e)}


@celery_app.task
def cleanup_inactive_games():
    """Очищает неактивные игры"""
    # Здесь будет логика очистки неактивных игр
    # Например, игры, которые не начались в течение часа
    pass


@celery_app.task
def update_game_statistics():
    """Обновляет статистику игр"""
    # Здесь будет логика обновления статистики
    pass


@celery_app.task
def send_chat_message(game_id: str, message_data: Dict[str, Any]):
    """Отправляет сообщение в чат игры"""
    try:
        centrifugo = CentrifugoService()
        centrifugo.send_chat_message(game_id, message_data)
        return {"status": "success", "game_id": game_id}
    except Exception as e:
        return {"status": "error", "error": str(e)} 