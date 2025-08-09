from sqlmodel import SQLModel , create_engine
from sqlmodel.ext.asyncio.session import AsyncSession   
from sqlalchemy.ext.asyncio import AsyncEngine 
from sqlalchemy.orm import sessionmaker 
from src.config import postgres_settings
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from sqlmodel import SQLModel

async_engine = AsyncEngine(create_engine(url=f'{postgres_settings.url}/{postgres_settings.database1}'))

async def create_db_if_not_exists(db_name:str):
    maintenance_url = async_engine.url.set(database="postgres")
    maintenance_engine = create_async_engine(maintenance_url, isolation_level="AUTOCOMMIT")
    try:
        async with maintenance_engine.connect() as conn:
            result = await conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'"))
            db_exists = result.scalar_one_or_none()
            if not db_exists:
                print(f"Database '{db_name}' does not exist. Creating it...")
                await conn.execute(text(f'CREATE DATABASE "{db_name}"'))
                print(f"Database '{db_name}' created successfully.")
            else:
                print(f"Database '{db_name}' already exists.")
    finally:
        await maintenance_engine.dispose()

async def init_postgres_db():
    await create_db_if_not_exists('datasets')
    async with async_engine.begin() as conn:
        # await conn.run_sync(SQLModel.metadata.drop_all)
        await conn.run_sync(SQLModel.metadata.create_all)
        print("Tables initilised successfully!")
        return

async def get_postgres_session():
    async_session = sessionmaker(bind=async_engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session