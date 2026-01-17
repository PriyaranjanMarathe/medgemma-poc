"""Database setup and models using SQLModel."""

from datetime import datetime
from typing import Optional
import json

from sqlmodel import Field, SQLModel, create_engine, Session, select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from src.core.config import settings


# Models
class Conversation(SQLModel, table=True):
    """Conversation/session model."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Message(SQLModel, table=True):
    """Individual message in a conversation."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversation.id")
    role: str  # "user" or "assistant"
    content: str
    image_paths: Optional[str] = None  # JSON list of paths
    created_at: datetime = Field(default_factory=datetime.utcnow)
    latency_ms: Optional[float] = None  # For assistant messages

    def get_image_paths(self) -> list[str]:
        """Parse image paths from JSON."""
        if self.image_paths:
            return json.loads(self.image_paths)
        return []

    def set_image_paths(self, paths: list[str]) -> None:
        """Serialize image paths to JSON."""
        self.image_paths = json.dumps(paths)


# Async engine
async_engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
)

AsyncSessionLocal = sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def init_db() -> None:
    """Initialize database tables."""
    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session() -> AsyncSession:
    """Get async database session."""
    async with AsyncSessionLocal() as session:
        yield session
