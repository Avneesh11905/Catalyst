from sqlalchemy.ext.asyncio import AsyncSession , AsyncConnection
from sqlalchemy import insert
from sqlmodel import select , delete , update
from uuid import UUID
from sklearn.base import BaseEstimator
from src.databases.Postgres.tables import  ModelsTable
from .models import ModelCreateModel

class ModelManager:
    @staticmethod
    async def create_model( model: ModelCreateModel , session: AsyncSession ):
        model = ModelsTable(**model.model_dump())
        session.add(model)
        await session.commit()
        return model

    @staticmethod
    async def get_models_by_dataset_id( dataset_id: UUID , session: AsyncSession ):
        statement = select(ModelsTable).where(ModelsTable.dataset_id == dataset_id)
        data = await session.execute(statement)
        result = data.scalars().all()
        return result
    