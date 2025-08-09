from pydantic import BaseModel
from uuid import UUID
from typing import Optional

class ModelCreateModel(BaseModel):
    user_id: UUID
    dataset_id: UUID
    storage_table_name: str
    model_name: str
    model: bytes    
    accuracy: Optional[float] = None

