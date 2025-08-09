from pydantic import BaseModel
from uuid import UUID
from typing import Optional

class UserCreateModel(BaseModel):
    username: str
    password: str
    full_name: str
    email: str
