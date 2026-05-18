from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.config import settings

# Async Engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,  # turn OFF in production
    pool_pre_ping=True,
    future=True,
    connect_args={
        "server_settings": {
            "client_encoding": "UTF8"
        }
    }
)

# Async Session Factory
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Dependency
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()