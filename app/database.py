from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
import os

DB = "postgresql+asyncpg://neondb_owner:npg_tLxEhoCM8f9T@ep-calm-mountain-a418iq50-pooler.us-east-1.aws.neon.tech/neondb"

DATABASE_URL = os.getenv("DATABASE_URL", DB)

engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

Base = declarative_base()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
