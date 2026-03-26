"""End-to-end tests for the P2P payment system via GraphQL API."""

from unittest.mock import AsyncMock, patch

import pytest

from app.models.user import User


def _gql(client, query, variables=None):
    """Helper to execute a GraphQL query/mutation."""
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    resp = client.post("/graphql", json=payload)
    assert resp.status_code == 200
    return resp.json()


def _seed_users(db):
    """Create two USD users for testing."""
    alice = User(name="Alice", email="alice@test.com", balance=1000.0, currency="USD")
    bob = User(name="Bob", email="bob@test.com", balance=500.0, currency="USD")
    db.add_all([alice, bob])
    db.commit()
    db.refresh(alice)
    db.refresh(bob)
    return alice, bob


def _seed_users_multi_currency(db):
    """Create users with different currencies."""
    alice = User(name="Alice", email="alice@test.com", balance=1000.0, currency="USD")
    charlie = User(name="Charlie", email="charlie@test.com", balance=1812.50, currency="CNY")
    db.add_all([alice, charlie])
    db.commit()
    db.refresh(alice)
    db.refresh(charlie)
    return alice, charlie


MOCK_RATES = {
    ("USD", "USD"): 1.0,
    ("CNY", "CNY"): 1.0,
    ("USD", "CNY"): 7.25,
    ("CNY", "USD"): 1 / 7.25,
}


async def _mock_get_exchange_rate(from_currency, to_currency):
    f, t = from_currency.upper(), to_currency.upper()
    rate = MOCK_RATES.get((f, t))
    if rate is None:
        raise Exception(f"Exchange rate not found for {f}/{t}")
    return rate


@pytest.fixture(autouse=True)
def mock_exchange_rate():
    with patch(
        "app.api.graphql.schema.get_exchange_rate",
        side_effect=_mock_get_exchange_rate,
    ):
        yield


SEND_MONEY_MUTATION = """
    mutation SendMoney($senderId: ID!, $receiverId: ID!, $amount: Float!) {
        sendMoney(senderId: $senderId, receiverId: $receiverId, amount: $amount) {
            success message
            transaction { id amount senderCurrency receiverCurrency convertedAmount status }
        }
    }
"""


class TestListUsers:
    def test_returns_seeded_users(self, client, db):
        _seed_users(db)
        result = _gql(client, "{ users { id name email balance currency } }")

        users = result["data"]["users"]
        assert len(users) == 2
        names = {u["name"] for u in users}
        assert names == {"Alice", "Bob"}
        assert all(u["currency"] == "USD" for u in users)

    def test_returns_empty_when_no_users(self, client):
        result = _gql(client, "{ users { id name } }")
        assert result["data"]["users"] == []


class TestGetUser:
    def test_returns_user_by_id(self, client, db):
        alice, _ = _seed_users(db)
        result = _gql(client, """
            query GetUser($id: ID!) { user(id: $id) { name balance currency } }
        """, {"id": str(alice.id)})

        user = result["data"]["user"]
        assert user["name"] == "Alice"
        assert user["balance"] == 1000.0
        assert user["currency"] == "USD"

    def test_returns_null_for_unknown_id(self, client):
        result = _gql(client, """
            query GetUser($id: ID!) { user(id: $id) { name } }
        """, {"id": "00000000-0000-0000-0000-000000000000"})

        assert result["data"]["user"] is None


class TestSendMoney:
    def test_successful_transfer_same_currency(self, client, db):
        alice, bob = _seed_users(db)

        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(alice.id),
            "receiverId": str(bob.id),
            "amount": 250.0,
        })

        data = result["data"]["sendMoney"]
        assert data["success"] is True
        assert data["transaction"]["amount"] == 250.0
        assert data["transaction"]["convertedAmount"] == 250.0
        assert data["transaction"]["senderCurrency"] == "USD"
        assert data["transaction"]["receiverCurrency"] == "USD"
        assert data["transaction"]["status"] == "completed"

        # Verify balances updated
        users_result = _gql(client, "{ users { name balance } }")
        users = {u["name"]: u["balance"] for u in users_result["data"]["users"]}
        assert users["Alice"] == 750.0
        assert users["Bob"] == 750.0

    def test_insufficient_balance(self, client, db):
        alice, bob = _seed_users(db)

        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(alice.id),
            "receiverId": str(bob.id),
            "amount": 9999.0,
        })

        data = result["data"]["sendMoney"]
        assert data["success"] is False
        assert "Insufficient balance" in data["message"]
        assert data["transaction"] is None

        # Verify balances unchanged
        users_result = _gql(client, "{ users { name balance } }")
        users = {u["name"]: u["balance"] for u in users_result["data"]["users"]}
        assert users["Alice"] == 1000.0
        assert users["Bob"] == 500.0

    def test_cannot_send_to_self(self, client, db):
        alice, _ = _seed_users(db)

        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(alice.id),
            "receiverId": str(alice.id),
            "amount": 100.0,
        })

        data = result["data"]["sendMoney"]
        assert data["success"] is False
        assert "yourself" in data["message"].lower()

    def test_zero_amount_rejected(self, client, db):
        alice, bob = _seed_users(db)

        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(alice.id),
            "receiverId": str(bob.id),
            "amount": 0.0,
        })

        assert result["data"]["sendMoney"]["success"] is False

    def test_negative_amount_rejected(self, client, db):
        alice, bob = _seed_users(db)

        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(alice.id),
            "receiverId": str(bob.id),
            "amount": -50.0,
        })

        assert result["data"]["sendMoney"]["success"] is False

    def test_nonexistent_sender(self, client, db):
        _, bob = _seed_users(db)

        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": "00000000-0000-0000-0000-000000000000",
            "receiverId": str(bob.id),
            "amount": 100.0,
        })

        assert result["data"]["sendMoney"]["success"] is False
        assert "not found" in result["data"]["sendMoney"]["message"].lower()


class TestCrossCurrencyTransfer:
    def test_usd_to_cny(self, client, db):
        alice, charlie = _seed_users_multi_currency(db)

        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(alice.id),
            "receiverId": str(charlie.id),
            "amount": 100.0,
        })

        data = result["data"]["sendMoney"]
        assert data["success"] is True
        assert data["transaction"]["amount"] == 100.0
        assert data["transaction"]["convertedAmount"] == 725.0
        assert data["transaction"]["senderCurrency"] == "USD"
        assert data["transaction"]["receiverCurrency"] == "CNY"

        # Verify balances
        users_result = _gql(client, "{ users { name balance } }")
        users = {u["name"]: u["balance"] for u in users_result["data"]["users"]}
        assert users["Alice"] == 900.0
        assert users["Charlie"] == 2537.50  # 1812.50 + 725.0

    def test_cny_to_usd(self, client, db):
        alice, charlie = _seed_users_multi_currency(db)

        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(charlie.id),
            "receiverId": str(alice.id),
            "amount": 725.0,
        })

        data = result["data"]["sendMoney"]
        assert data["success"] is True
        assert data["transaction"]["amount"] == 725.0
        assert data["transaction"]["senderCurrency"] == "CNY"
        assert data["transaction"]["receiverCurrency"] == "USD"
        # 725 / 7.25 = 100.0
        assert abs(data["transaction"]["convertedAmount"] - 100.0) < 0.01

        # Verify balances
        users_result = _gql(client, "{ users { name balance } }")
        users = {u["name"]: u["balance"] for u in users_result["data"]["users"]}
        assert users["Charlie"] == 1087.50  # 1812.50 - 725.0
        assert abs(users["Alice"] - 1100.0) < 0.01

    def test_cross_currency_message_shows_conversion(self, client, db):
        alice, charlie = _seed_users_multi_currency(db)

        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(alice.id),
            "receiverId": str(charlie.id),
            "amount": 100.0,
        })

        msg = result["data"]["sendMoney"]["message"]
        assert "USD" in msg
        assert "CNY" in msg
        assert "725.00" in msg


class TestExchangeRateError:
    def test_send_money_fails_when_rate_unavailable(self, client, db):
        alice = User(name="Alice", email="alice@test.com", balance=1000.0, currency="USD")
        dave = User(name="Dave", email="dave@test.com", balance=500.0, currency="EUR")
        db.add_all([alice, dave])
        db.commit()
        db.refresh(alice)
        db.refresh(dave)

        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(alice.id),
            "receiverId": str(dave.id),
            "amount": 100.0,
        })

        data = result["data"]["sendMoney"]
        assert data["success"] is False
        assert "exchange rate" in data["message"].lower() or "not found" in data["message"].lower()


class TestTransactionHistory:
    def test_shows_sent_and_received(self, client, db):
        alice, bob = _seed_users(db)

        _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(alice.id),
            "receiverId": str(bob.id),
            "amount": 100.0,
        })

        result = _gql(client, """
            query GetTransactions($userId: ID!) {
                transactions(userId: $userId) {
                    amount
                    sender { name }
                    receiver { name }
                }
            }
        """, {"userId": str(alice.id)})

        txns = result["data"]["transactions"]
        assert len(txns) == 1
        assert txns[0]["amount"] == 100.0
        assert txns[0]["sender"]["name"] == "Alice"
        assert txns[0]["receiver"]["name"] == "Bob"

        # Bob should also see the same transaction
        result = _gql(client, """
            query GetTransactions($userId: ID!) {
                transactions(userId: $userId) { amount }
            }
        """, {"userId": str(bob.id)})

        assert len(result["data"]["transactions"]) == 1

    def test_empty_history(self, client, db):
        alice, _ = _seed_users(db)

        result = _gql(client, """
            query GetTransactions($userId: ID!) {
                transactions(userId: $userId) { id }
            }
        """, {"userId": str(alice.id)})

        assert result["data"]["transactions"] == []

    def test_multiple_transactions_ordered_desc(self, client, db):
        alice, bob = _seed_users(db)

        for amount in [50.0, 75.0, 25.0]:
            _gql(client, SEND_MONEY_MUTATION, {
                "senderId": str(alice.id),
                "receiverId": str(bob.id),
                "amount": amount,
            })

        result = _gql(client, """
            query GetTransactions($userId: ID!) {
                transactions(userId: $userId) { amount }
            }
        """, {"userId": str(alice.id)})

        txns = result["data"]["transactions"]
        assert len(txns) == 3
        assert txns[0]["amount"] == 25.0
        assert txns[1]["amount"] == 75.0
        assert txns[2]["amount"] == 50.0


class TestFullFlow:
    def test_complete_payment_flow(self, client, db):
        alice, bob = _seed_users(db)

        # 1. List users
        result = _gql(client, "{ users { id name balance currency } }")
        assert len(result["data"]["users"]) == 2

        # 2. Check Alice's balance
        result = _gql(client, """
            query GetUser($id: ID!) { user(id: $id) { name balance currency } }
        """, {"id": str(alice.id)})
        assert result["data"]["user"]["balance"] == 1000.0
        assert result["data"]["user"]["currency"] == "USD"

        # 3. Alice sends $300 to Bob
        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(alice.id),
            "receiverId": str(bob.id),
            "amount": 300.0,
        })
        assert result["data"]["sendMoney"]["success"] is True

        # 4. Verify balances
        result = _gql(client, """
            query GetUser($id: ID!) { user(id: $id) { balance } }
        """, {"id": str(alice.id)})
        assert result["data"]["user"]["balance"] == 700.0

        result = _gql(client, """
            query GetUser($id: ID!) { user(id: $id) { balance } }
        """, {"id": str(bob.id)})
        assert result["data"]["user"]["balance"] == 800.0

    def test_cross_currency_full_flow(self, client, db):
        alice, charlie = _seed_users_multi_currency(db)

        # Alice (USD) sends $200 to Charlie (CNY)
        result = _gql(client, SEND_MONEY_MUTATION, {
            "senderId": str(alice.id),
            "receiverId": str(charlie.id),
            "amount": 200.0,
        })
        assert result["data"]["sendMoney"]["success"] is True

        # Alice balance: 1000 - 200 = 800 USD
        result = _gql(client, """
            query GetUser($id: ID!) { user(id: $id) { balance currency } }
        """, {"id": str(alice.id)})
        assert result["data"]["user"]["balance"] == 800.0
        assert result["data"]["user"]["currency"] == "USD"

        # Charlie balance: 1812.50 + (200 * 7.25) = 1812.50 + 1450 = 3262.50 CNY
        result = _gql(client, """
            query GetUser($id: ID!) { user(id: $id) { balance currency } }
        """, {"id": str(charlie.id)})
        assert result["data"]["user"]["balance"] == 3262.50
        assert result["data"]["user"]["currency"] == "CNY"
