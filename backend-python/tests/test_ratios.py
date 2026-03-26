from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


MOCK_FMP_RESPONSE = [
    {
        "symbol": "AAPL",
        "date": "2025-09-28",
        "period": "FY",
        "currentRatio": 0.8673,
        "quickRatio": 0.8267,
        "debtEquityRatio": 4.5577,
    }
]


def _gql(client, query, variables=None):
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    return client.post("/graphql", json=payload).json()


class TestRatiosRESTEndpoint:
    @patch("app.services.fmp_service.httpx.AsyncClient")
    def test_get_ratio_success(self, mock_client_cls, client):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = MOCK_FMP_RESPONSE

        mock_instance = AsyncMock()
        mock_instance.get.return_value = mock_resp
        mock_instance.__aenter__ = AsyncMock(return_value=mock_instance)
        mock_instance.__aexit__ = AsyncMock(return_value=False)
        mock_client_cls.return_value = mock_instance

        resp = client.get("/api/ratios/AAPL")
        assert resp.status_code == 200
        data = resp.json()
        assert data["symbol"] == "AAPL"
        assert data["current_ratio"] == 0.8673
        assert data["quick_ratio"] == 0.8267
        assert data["debt_equity_ratio"] == 4.5577

    @patch("app.services.fmp_service.httpx.AsyncClient")
    def test_get_ratio_not_found(self, mock_client_cls, client):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = []

        mock_instance = AsyncMock()
        mock_instance.get.return_value = mock_resp
        mock_instance.__aenter__ = AsyncMock(return_value=mock_instance)
        mock_instance.__aexit__ = AsyncMock(return_value=False)
        mock_client_cls.return_value = mock_instance

        resp = client.get("/api/ratios/INVALID")
        assert resp.status_code == 404

    @patch("app.services.fmp_service.httpx.AsyncClient")
    def test_get_ratio_api_failure(self, mock_client_cls, client):
        mock_resp = MagicMock()
        mock_resp.status_code = 500

        mock_instance = AsyncMock()
        mock_instance.get.return_value = mock_resp
        mock_instance.__aenter__ = AsyncMock(return_value=mock_instance)
        mock_instance.__aexit__ = AsyncMock(return_value=False)
        mock_client_cls.return_value = mock_instance

        resp = client.get("/api/ratios/AAPL")
        assert resp.status_code == 502


class TestRatiosGraphQL:
    @patch("app.api.graphql.schema.get_current_ratio")
    def test_financial_ratios_query(self, mock_get_ratio, client):
        mock_get_ratio.return_value = {
            "symbol": "AAPL",
            "current_ratio": 0.8673,
            "quick_ratio": 0.8267,
            "debt_equity_ratio": 4.5577,
            "period": "FY",
            "date": "2025-09-28",
        }

        result = _gql(
            client,
            """
            query {
                financialRatios(symbol: "AAPL") {
                    symbol
                    currentRatio
                    quickRatio
                    debtEquityRatio
                    period
                    date
                }
            }
            """,
        )

        data = result["data"]["financialRatios"]
        assert data["symbol"] == "AAPL"
        assert data["currentRatio"] == 0.8673
        assert data["quickRatio"] == 0.8267
