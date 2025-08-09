from pydantic import BaseModel
from uuid import UUID
from typing import Optional

class DatasetCreateModel(BaseModel):
    user_id: UUID
    dataset_name: str
    status: str
