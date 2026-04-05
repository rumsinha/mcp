from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8')

    DATABASE_URL: str
    API_HOST: str = '0.0.0.0'
    API_PORT: int = 8000
    MCP_HOST: str = '0.0.0.0'
    MCP_PORT: int = 8001

settings = Settings()

engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    echo=False,
    connect_args={"server_settings": {"search_path": "olist"}},  # ← sets default schema
)

AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

async def get_db():
    '''FastAPI dependency: yields an async DB session.'''
    async with AsyncSessionLocal() as session:
        yield session

import asyncio

async def test_connection():
    async with AsyncSessionLocal() as session:
        result = await session.execute(__import__('sqlalchemy').text('SELECT 1 AS alive'))
        row = result.fetchone()
        print(f"✅ DB connection successful — PostgreSQL replied: {row.alive}")

async def test_tables():
    async with AsyncSessionLocal() as session:
        for table in ('orders', 'customers', 'order_items'):
            try:
                result = await session.execute(
                    __import__('sqlalchemy').text(f'SELECT COUNT(*) AS n FROM {table}')
                )
                count = result.fetchone().n
                print(f"  ✅ {table:<20} → {count:,} rows")
            except Exception as e:
                print(f"  ❌ {table:<20} → FAILED: {e}")


if __name__ == '__main__':
    # asyncio.run(test_connection())
    asyncio.run(test_tables())