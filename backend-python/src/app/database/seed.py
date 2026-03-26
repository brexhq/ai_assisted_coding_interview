from sqlalchemy.orm import Session

from ..models.message import Message
from ..models.user import User


def seed_database(db: Session):
    # Create messages
    messages = [
        Message(content="Hello World"),
    ]
    db.add_all(messages)

    # Create demo users with starting balances
    users = [
        User(name="Alice Johnson", email="alice@example.com", balance=1000.00, currency="USD"),
        User(name="Bob Smith", email="bob@example.com", balance=500.00, currency="USD"),
        User(name="Charlie Brown", email="charlie@example.com", balance=1812.50, currency="CNY"),
    ]
    db.add_all(users)

    db.commit()
