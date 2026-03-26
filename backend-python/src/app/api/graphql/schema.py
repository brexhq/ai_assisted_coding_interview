from datetime import datetime
from typing import List, Optional
from uuid import UUID

import strawberry
from fastapi import Depends
from sqlalchemy import or_
from sqlalchemy.orm import Session
from strawberry.types import Info

from ...database.session import get_db
from ...models.message import Message as MessageModel
from ...models.transaction import Transaction as TransactionModel
from ...models.user import User as UserModel
from ...services.exchange_rate_service import get_exchange_rate
from ...services.fmp_service import get_current_ratio

CURRENCY_SYMBOLS = {
    "USD": "$",
    "CNY": "¥",
}


@strawberry.type
class Message:
    id: UUID
    content: str
    created_at: datetime


@strawberry.type
class UserType:
    id: UUID
    name: str
    email: str
    balance: float
    currency: str
    created_at: datetime


@strawberry.type
class TransactionType:
    id: UUID
    sender_id: UUID
    receiver_id: UUID
    amount: float
    sender_currency: str
    receiver_currency: str
    converted_amount: float
    status: str
    created_at: datetime

    @strawberry.field
    def sender(self, info: Info) -> UserType:
        db: Session = info.context["db"]
        return db.query(UserModel).filter(UserModel.id == self.sender_id).first()  # type: ignore

    @strawberry.field
    def receiver(self, info: Info) -> UserType:
        db: Session = info.context["db"]
        return db.query(UserModel).filter(UserModel.id == self.receiver_id).first()  # type: ignore


@strawberry.type
class ExchangeRateType:
    from_currency: str
    to_currency: str
    rate: float


@strawberry.type
class FinancialRatioType:
    symbol: str
    current_ratio: Optional[float] = None
    quick_ratio: Optional[float] = None
    debt_equity_ratio: Optional[float] = None
    period: Optional[str] = None
    date: Optional[str] = None


@strawberry.type
class SendMoneyResult:
    success: bool
    message: str
    transaction: Optional[TransactionType] = None


async def get_context(db: Session = Depends(get_db)):
    return {"db": db}


@strawberry.type
class Query:
    @strawberry.field
    def latest_messages(self, info: Info, limit: Optional[int] = 10) -> List[Message]:
        db: Session = info.context["db"]
        return (
            db.query(MessageModel)
            .order_by(MessageModel.created_at.desc())
            .limit(limit)
            .all()
        )

    @strawberry.field
    def users(self, info: Info) -> List[UserType]:
        db: Session = info.context["db"]
        return db.query(UserModel).order_by(UserModel.name).all()  # type: ignore

    @strawberry.field
    def user(self, info: Info, id: strawberry.ID) -> Optional[UserType]:
        db: Session = info.context["db"]
        return db.query(UserModel).filter(UserModel.id == UUID(id)).first()  # type: ignore

    @strawberry.field
    async def exchange_rate(
        self, from_currency: str, to_currency: str
    ) -> ExchangeRateType:
        rate = await get_exchange_rate(from_currency, to_currency)
        return ExchangeRateType(
            from_currency=from_currency.upper(),
            to_currency=to_currency.upper(),
            rate=rate,
        )

    @strawberry.field
    async def financial_ratios(self, symbol: str) -> FinancialRatioType:
        data = await get_current_ratio(symbol)
        return FinancialRatioType(**data)

    @strawberry.field
    def transactions(self, info: Info, user_id: strawberry.ID) -> List[TransactionType]:
        db: Session = info.context["db"]
        uid = UUID(user_id)
        return (
            db.query(TransactionModel)
            .filter(
                or_(
                    TransactionModel.sender_id == uid,
                    TransactionModel.receiver_id == uid,
                )
            )
            .order_by(TransactionModel.created_at.desc())
            .all()
        )  # type: ignore


@strawberry.type
class Mutation:
    @strawberry.field
    def create_message(self, info: Info) -> Message:
        db: Session = info.context["db"]
        message = MessageModel()
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    @strawberry.mutation
    async def send_money(
        self,
        info: Info,
        sender_id: strawberry.ID,
        receiver_id: strawberry.ID,
        amount: float,
    ) -> SendMoneyResult:
        db: Session = info.context["db"]

        sender_uuid = UUID(str(sender_id))
        receiver_uuid = UUID(str(receiver_id))

        if sender_uuid == receiver_uuid:
            return SendMoneyResult(
                success=False, message="Cannot send money to yourself"
            )

        if amount <= 0:
            return SendMoneyResult(
                success=False, message="Amount must be greater than zero"
            )

        sender = db.query(UserModel).filter(UserModel.id == sender_uuid).first()
        receiver = db.query(UserModel).filter(UserModel.id == receiver_uuid).first()

        if not sender or not receiver:
            return SendMoneyResult(success=False, message="User not found")

        if sender.balance < amount:
            return SendMoneyResult(success=False, message="Insufficient balance")

        try:
            rate = await get_exchange_rate(sender.currency, receiver.currency)
        except Exception as e:
            return SendMoneyResult(
                success=False,
                message=f"Failed to fetch exchange rate: {e.detail if hasattr(e, 'detail') else str(e)}",
            )
        converted = round(amount * rate, 2)

        sender.balance -= amount
        receiver.balance += converted

        txn = TransactionModel(
            sender_id=sender.id,
            receiver_id=receiver.id,
            amount=amount,
            sender_currency=sender.currency,
            receiver_currency=receiver.currency,
            converted_amount=converted,
            status="completed",
        )
        db.add(txn)
        db.commit()
        db.refresh(txn)

        s_sym = CURRENCY_SYMBOLS.get(sender.currency, "")
        r_sym = CURRENCY_SYMBOLS.get(receiver.currency, "")
        if sender.currency == receiver.currency:
            msg = f"Sent {s_sym}{amount:.2f} {sender.currency} to {receiver.name}"
        else:
            msg = (
                f"Sent {s_sym}{amount:.2f} {sender.currency} → "
                f"{r_sym}{converted:.2f} {receiver.currency} to {receiver.name}"
            )

        return SendMoneyResult(
            success=True,
            message=msg,
            transaction=txn,  # type: ignore
        )


schema = strawberry.Schema(query=Query, mutation=Mutation)
