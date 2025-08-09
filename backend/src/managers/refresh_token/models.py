from pydantic import BaseModel
from uuid import UUID
from typing import Optional


class RefreshTokenInsertModel(BaseModel):
    user_id: UUID
    refresh_token: str
    