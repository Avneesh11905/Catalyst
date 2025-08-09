from sqlalchemy.ext.asyncio import AsyncSession 
from sqlalchemy import insert
from sqlmodel import select , update , delete
from uuid import UUID
from src.config import postgres_settings
from src.databases.Postgres.tables import  DatasetsTable
from .models import DatasetCreateModel
import pandas as pd
import asyncpg

def pandas_to_sql_type(dtype):
    """Maps pandas dtype to a PostgreSQL type string."""
    if pd.api.types.is_integer_dtype(dtype):
        return 'BIGINT'
    if pd.api.types.is_float_dtype(dtype):
        return 'DOUBLE PRECISION'
    if pd.api.types.is_datetime64_any_dtype(dtype):
        return 'TIMESTAMP'
    if pd.api.types.is_bool_dtype(dtype):
        return 'BOOLEAN'
    return 'TEXT'

def generate_create_table_sql(table_name: str, df: pd.DataFrame) -> str:
    df.dropna(axis=1, how='all', inplace=True)
    sanitized_columns = {col: col.lower().replace(' ', '_').replace('-', '_') for col in df.columns}
    df.rename(columns=sanitized_columns, inplace=True)
    
    column_defs = [
        f'"{col_name}" {pandas_to_sql_type(dtype)}'
        for col_name, dtype in df.dtypes.items()
    ]
    
    return f'CREATE TABLE IF NOT EXISTS "{table_name}" ({", ".join(column_defs)});'

async def csv_to_postgres(df: pd.DataFrame, table_name: str, conn_params: dict):
    conn = None 
    try:
        create_sql = generate_create_table_sql(table_name, df)
        for col in df.columns:
            if pandas_to_sql_type(df[col].dtype) == 'TEXT':
                df[col] = df[col].apply(lambda x: str(x) if pd.notna(x) else None)
        
        conn = await asyncpg.connect(**conn_params)
        async with conn.transaction():
            await conn.execute(create_sql)
            await conn.copy_records_to_table(
                table_name,
                records=list(df.to_records(index=False)),
                columns=list(df.columns)
            )
        print(f"\nSuccessfully created and populated table '{table_name}'.")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if conn:
            await conn.close()

async def delete_datatable(storage_table_name: str, conn_params: dict):
    conn = None 
    try:
        delete_sql = f'DROP TABLE IF EXISTS "{storage_table_name}"'
        conn = await asyncpg.connect(**conn_params)
        await conn.execute(delete_sql)
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if conn:
            await conn.close()

db_params = postgres_settings.model_dump(exclude={'url','database1'})
db_params['database'] = db_params.pop('database2')


class DatasetManager:
    @staticmethod
    async def create_dataset_table(dataset: pd.DataFrame, dataset_model: DatasetCreateModel , session: AsyncSession ):
        storage_table_name = f'{dataset_model.user_id}_{dataset_model.dataset_name}_{dataset_model.status}'
        try :
            await csv_to_postgres(dataset, dataset_row.storage_table_name, db_params)
        except Exception as e:
            print(f"Initial data insertion failed. Aborting. Error: {e}")
            return 
        try :
            dataset_row = DatasetsTable(**dataset_model.model_dump())
            dataset_row.storage_table_name =storage_table_name
            session.add(dataset_row)
            await session.commit()
            return dataset_row
        except Exception as e:
            print(f"Metadata registration failed. Error: {e}")
            await session.rollback() 
            await delete_datatable(storage_table_name, db_params) 
            return
    
    @staticmethod
    async def get_dataset_names_by_user_id( user_id: UUID , session: AsyncSession ) -> list[str]:
        statement = select(DatasetsTable.dataset_name).where(DatasetsTable.user_id == user_id)
        data = await session.execute(statement)
        result = data.scalars().all()
        return result

    @staticmethod
    async def get_storage_table_name_by_dataset_id( dataset_id: UUID , session: AsyncSession ) -> str:
        statement = select(DatasetsTable.storage_table_name).where(DatasetsTable.dataset_id == dataset_id)
        data = await session.execute(statement)
        result = data.scalars().first()
        return result

    async def delete_dataset_by_dataset_id(self, dataset_id: UUID , session: AsyncSession ):
        statement = delete(DatasetsTable).where(DatasetsTable.dataset_id == dataset_id)
        storage_table_name = await self.get_storage_table_name_by_dataset_id(dataset_id, session)
        await delete_datatable(storage_table_name, db_params)
        await session.execute(statement)    
        await session.commit()  
    
    async def delete_datasets_of_user_by_id(self, user_id: UUID , session: AsyncSession ):
        statement = select(DatasetsTable.storage_table_name).where(DatasetsTable.user_id == user_id)
        data = await session.execute(statement)
        result = data.scalars().all()
        for storage_table_name in result:
            await delete_datatable(storage_table_name, db_params)
        statement = delete(DatasetsTable).where(DatasetsTable.user_id == user_id)
        await session.execute(statement)
        await session.commit()


dataset_manager = DatasetManager()
