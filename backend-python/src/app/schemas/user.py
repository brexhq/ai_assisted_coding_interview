from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class UserBase(BaseModel):
    name: str
    email: str


class UserCreate(UserBase):
    pass


class User(UserBase):
    id: UUID
    balance: float
    currency: str
    created_at: datetime

    class Config:
        from_attributes = True
