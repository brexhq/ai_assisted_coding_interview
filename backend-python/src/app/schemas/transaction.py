from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class TransactionBase(BaseModel):
    sender_id: UUID
    receiver_id: UUID
    amount: float


class TransactionCreate(TransactionBase):
    pass


class Transaction(TransactionBase):
    id: UUID
    sender_currency: str
    receiver_currency: str
    converted_amount: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
