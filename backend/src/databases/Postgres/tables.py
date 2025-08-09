from sqlmodel import Field , SQLModel 
from sqlalchemy import Column, LargeBinary
from datetime import datetime 
from uuid import uuid4 , UUID 
from typing import Optional

""" 
    # : editable 
    ## : required
"""

class UsersTable(SQLModel , table=True):
    __tablename__= 'users_table'
    user_id : UUID = Field(default_factory=uuid4 , primary_key=True)
    username: str = Field(unique=True, nullable=False , index=True ) ##
    password: str = Field(nullable=False, repr=False) ##
    full_name: str = Field(nullable=False) ##
    email: str = Field(unique=True, nullable=False) ##
    registered_at: datetime = Field(default_factory=datetime.now, nullable=False)
    last_updated_at: datetime = Field(default_factory=datetime.now, nullable=False) #
    last_login: datetime = Field(default_factory=datetime.now, nullable=False) #

class RefreshTokenTable(SQLModel , table=True):
    __tablename__= 'refresh_token_table'
    refresh_token: str = Field(primary_key=True)
    user_id: UUID = Field(foreign_key=f'{UsersTable.__tablename__}.user_id', nullable=False) ##
    is_blacklisted: bool = Field(default=False, nullable=False)

class LogsTable(SQLModel , table=True):
    __tablename__= 'logs_table'
    log_id: UUID = Field(default_factory=uuid4 , primary_key=True)
    user_id: UUID = Field(foreign_key=f'{UsersTable.__tablename__}.user_id', nullable=False)
    log_type: str = Field(nullable=False)
    message: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.now, nullable=False)

class DatasetsTable(SQLModel, table=True):
    __tablename__ = 'datasets_table'
    dataset_id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key='users_table.user_id' , nullable=False) ##
    dataset_name: str = Field(nullable=False)  ##
    storage_table_name: str = Field(unique=True, nullable=False) ##
    status: str = Field(default="initial", index=True) # e.g., "initial", "processed" , "in_progress" ##
    created_at: datetime = Field(default_factory=datetime.now)
    
class ModelsTable(SQLModel , table=True):
    __tablename__= 'models_table'
    model_id : UUID = Field(default_factory=uuid4 , primary_key=True)
    user_id: UUID = Field(foreign_key=f'{UsersTable.__tablename__}.user_id', nullable=False ) ##
    dataset_id: UUID = Field(foreign_key=f'{DatasetsTable.__tablename__}.dataset_id', nullable=False)  ##
    storage_table_name: str = Field(nullable=False) ##
    model_name: str = Field(nullable=False,unique=True) ##
    model: bytes = Field(sa_column=Column(LargeBinary)) ##
    accuracy: Optional[float] = None ##
    created_at: datetime = Field(default_factory=datetime.now, nullable=False)