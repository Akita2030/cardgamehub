from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer, JSON, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

from app.domain.entities.game import GameStatus, GameType

Base = declarative_base()


class UserModel(Base):
    """SQLAlchemy модель пользователя"""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class GameModel(Base):
    """SQLAlchemy модель игры"""
    __tablename__ = "games"
    
    id = Column(UUID(as_uuid=True), primary_key=True, index=True)
    name = Column(String, nullable=False)
    game_type = Column(SQLEnum(GameType), nullable=False)
    max_players = Column(Integer, nullable=False)
    min_players = Column(Integer, nullable=False)
    status = Column(SQLEnum(GameStatus), default=GameStatus.WAITING)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime)
    finished_at = Column(DateTime)
    game_state = Column(JSON, default=dict)
    settings = Column(JSON, default=dict)
    
    # Relationships
    creator = relationship("UserModel", foreign_keys=[created_by])
    players = relationship("GamePlayerModel", back_populates="game", cascade="all, delete-orphan")


class GamePlayerModel(Base):
    """SQLAlchemy модель игрока в игре"""
    __tablename__ = "game_players"
    
    id = Column(UUID(as_uuid=True), primary_key=True, index=True)
    game_id = Column(UUID(as_uuid=True), ForeignKey("games.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    username = Column(String, nullable=False)
    is_ready = Column(Boolean, default=False)
    is_connected = Column(Boolean, default=True)
    joined_at = Column(DateTime, default=datetime.utcnow)
    score = Column(Integer, default=0)
    
    # Relationships
    game = relationship("GameModel", back_populates="players")
    user = relationship("UserModel")


class ChatMessageModel(Base):
    """SQLAlchemy модель сообщения чата"""
    __tablename__ = "chat_messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, index=True)
    game_id = Column(UUID(as_uuid=True), ForeignKey("games.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    username = Column(String, nullable=False)
    content = Column(String, nullable=False)
    message_type = Column(String, default="text")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    game = relationship("GameModel")
    user = relationship("UserModel") 