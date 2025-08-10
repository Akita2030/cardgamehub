from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas.auth import UserRegisterRequest, UserLoginRequest, UserResponse, TokenResponse
from app.application.use_cases.auth_use_cases import RegisterUserUseCase, LoginUserUseCase
from app.domain.services.auth_service import AuthService
from app.infrastructure.database.session import get_db
from app.infrastructure.repositories.user_repository_impl import SQLAlchemyUserRepository

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Демо пользователи
DEMO_USERS = {
    "demo@example.com": {
        "id": "demo-user-123",
        "email": "demo@example.com",
        "username": "DemoUser",
        "hashed_password": "hashed_password_123",
        "is_active": True
    }
}

async def get_user_repository(db: AsyncSession = Depends(get_db)) -> SQLAlchemyUserRepository:
    """Dependency для получения репозитория пользователей"""
    return SQLAlchemyUserRepository(db)


@router.post("/register", response_model=UserResponse)
async def register_user(
    request: UserRegisterRequest,
    user_repo: SQLAlchemyUserRepository = Depends(get_user_repository),
    auth_service: AuthService = Depends(lambda: AuthService())
):
    """Регистрирует нового пользователя (демо версия)"""
    # Проверяем, существует ли пользователь
    if request.email in DEMO_USERS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Создаем демо пользователя
    new_user_id = f"demo-user-{len(DEMO_USERS) + 1}"
    DEMO_USERS[request.email] = {
        "id": new_user_id,
        "email": request.email,
        "username": request.username,
        "hashed_password": "hashed_password_demo",
        "is_active": True
    }
    
    return UserResponse(
        id=new_user_id,
        email=request.email,
        username=request.username,
        is_active=True
    )


@router.post("/login", response_model=TokenResponse)
async def login_user(
    request: UserLoginRequest,
    user_repo: SQLAlchemyUserRepository = Depends(get_user_repository),
    auth_service: AuthService = Depends(lambda: AuthService())
):
    """Аутентифицирует пользователя (демо версия)"""
    # Ищем пользователя в демо данных
    user_data = DEMO_USERS.get(request.email)
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # В демо версии принимаем любой пароль
    if not user_data["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is deactivated"
        )
    
    # Создаем демо токен
    demo_token = f"demo_token_{user_data['id']}_{hash(request.email)}"
    
    return TokenResponse(
        access_token=demo_token,
        token_type="bearer",
        user=UserResponse(
            id=user_data["id"],
            email=user_data["email"],
            username=user_data["username"],
            is_active=user_data["is_active"]
        )
    ) 