from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import os

# CHANGE "YOUR_PASSWORD" to your MySQL password
DATABASE_URL = "mysql+asyncmy://root:Sureshreeta%402004@localhost/airport_db?charset=utf8mb4"

engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
