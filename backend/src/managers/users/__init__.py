from sqlalchemy import insert
from sqlmodel import select , delete , update ,exists
from sqlalchemy.ext.asyncio import AsyncSession , AsyncConnection
from uuid import UUID
from src.databases.Postgres.tables import  UsersTable
from .models import UserCreateModel
from ..dataset import dataset_manager

class UsersManager:
    @staticmethod
    async def create_user( user: UserCreateModel , session: AsyncSession ) -> UsersTable:
        new_user = UsersTable(**user.model_dump())
        session.add(new_user)
        await session.commit()
        return new_user
    @staticmethod
    async def delete_user( user_id: UUID , session: AsyncSession ):
        await dataset_manager.delete_datasets_of_user_by_id(user_id, session)
        statement = delete(UsersTable).where(UsersTable.user_id == user_id)
        await session.execute(statement)
        await session.commit()  
    @staticmethod
    async def get_user_by_id( user_id: UUID , session: AsyncSession ) -> UsersTable:
        statement = select(UsersTable).where(UsersTable.user_id == user_id)
        data = await session.execute(statement)
        result = data.scalars().first()
        return result
    @staticmethod
    async def get_user_by_username( username: str , session: AsyncSession ) -> UsersTable:
        statement = select(UsersTable).where(UsersTable.username == username)
        data = await session.execute(statement)
        result = data.scalars().first()
        return result
    @staticmethod
    async def verify_if_username_exists( username: str , session: AsyncSession ) -> bool:
        statement = select(UsersTable).where(UsersTable.username == username)
        statement = select(exists().where(UsersTable.username == username))
        data = await session.execute(statement) 
        return data.scalars().first()
    @staticmethod
    async def verify_if_email_exists( email: str , session: AsyncSession ) -> bool:
        statement = select(exists().where(UsersTable.email == email))
        data = await session.execute(statement)
        return data.scalars().first()

user_manager = UsersManager()