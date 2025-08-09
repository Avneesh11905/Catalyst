from sqlalchemy import insert
from sqlmodel import select , delete , update ,exists
from sqlalchemy.ext.asyncio import AsyncSession , AsyncConnection
from src.databases.Postgres.tables import  RefreshTokenTable
from .models import RefreshTokenInsertModel
from uuid import UUID

class RefreshTokenManager:
    @staticmethod
    async def create_refresh_token( refresh_token: RefreshTokenInsertModel , session: AsyncSession ):
        refresh_token = RefreshTokenTable(**refresh_token.model_dump())
        session.add(refresh_token)
        await session.commit()
        return refresh_token
    @staticmethod
    async def get_refresh_token_by_user_id( user_id: UUID , session: AsyncSession ):
        statement = select(RefreshTokenTable).where(RefreshTokenTable.user_id == user_id)
        data = await session.execute(statement)
        result = data.scalars().first()
        return result