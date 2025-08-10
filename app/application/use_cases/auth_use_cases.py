from typing import Optional, Tuple
from uuid import UUID

from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.auth_service import AuthService


class RegisterUserUseCase:
    """Use case для регистрации пользователя"""
    
    def __init__(self, user_repository: UserRepository, auth_service: AuthService):
        self.user_repository = user_repository
        self.auth_service = auth_service
    
    async def execute(self, username: str, email: str, password: str) -> Tuple[User, str]:
        """Выполняет регистрацию пользователя"""
        # Проверяем, что пользователь не существует
        existing_user = await self.user_repository.get_by_username(username)
        if existing_user:
            raise ValueError("Username already exists")
        
        existing_email = await self.user_repository.get_by_email(email)
        if existing_email:
            raise ValueError("Email already exists")
        
        # Создаем пользователя
        hashed_password = self.auth_service.get_password_hash(password)
        user = User.create(username=username, email=email, hashed_password=hashed_password)
        
        # Сохраняем в базу
        saved_user = await self.user_repository.create(user)
        
        # Создаем токен
        token = self.auth_service.create_access_token(data={"sub": str(saved_user.id)})
        
        return saved_user, token


class LoginUserUseCase:
    """Use case для входа пользователя"""
    
    def __init__(self, user_repository: UserRepository, auth_service: AuthService):
        self.user_repository = user_repository
        self.auth_service = auth_service
    
    async def execute(self, username: str, password: str) -> Tuple[User, str]:
        """Выполняет вход пользователя"""
        # Получаем пользователя
        user = await self.user_repository.get_by_username(username)
        if not user:
            raise ValueError("Invalid username or password")
        
        # Проверяем пароль
        if not self.auth_service.authenticate_user(user, password):
            raise ValueError("Invalid username or password")
        
        # Обновляем время последней активности
        user.update_last_seen()
        await self.user_repository.update(user)
        
        # Создаем токен
        token = self.auth_service.create_access_token(data={"sub": str(user.id)})
        
        return user, token


class GetCurrentUserUseCase:
    """Use case для получения текущего пользователя"""
    
    def __init__(self, user_repository: UserRepository, auth_service: AuthService):
        self.user_repository = user_repository
        self.auth_service = auth_service
    
    async def execute(self, token: str) -> Optional[User]:
        """Получает текущего пользователя по токену"""
        payload = self.auth_service.verify_token(token)
        if not payload:
            return None
        
        user_id = payload.get("sub")
        if not user_id:
            return None
        
        try:
            user_uuid = UUID(user_id)
            return await self.user_repository.get_by_id(user_uuid)
        except ValueError:
            return None 