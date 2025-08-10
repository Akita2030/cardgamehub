from pydantic import BaseModel, EmailStr


class UserRegisterRequest(BaseModel):
    """Схема для регистрации пользователя"""
    username: str
    email: EmailStr
    password: str


class UserLoginRequest(BaseModel):
    """Схема для входа пользователя"""
    username: str
    password: str


class UserResponse(BaseModel):
    """Схема ответа с данными пользователя"""
    id: str
    username: str
    email: str
    is_active: bool
    is_verified: bool
    created_at: str
    updated_at: str


class TokenResponse(BaseModel):
    """Схема ответа с токеном"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class AuthResponse(BaseModel):
    """Схема ответа аутентификации"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse 