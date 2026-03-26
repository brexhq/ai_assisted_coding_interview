import httpx
from fastapi import HTTPException

from ..config import FMP_API_KEY, FMP_BASE_URL


async def get_current_ratio(symbol: str) -> dict:
    """Fetch the latest financial ratios for a given stock symbol from FMP."""
    if not FMP_API_KEY:
        raise HTTPException(status_code=500, detail="FMP API key not configured")

    url = f"{FMP_BASE_URL}/ratios/{symbol.upper()}"
    params = {"limit": 1, "apikey": FMP_API_KEY}

    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params, timeout=10.0)

    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Failed to fetch data from FMP")

    data = resp.json()

    if not data or not isinstance(data, list) or len(data) == 0:
        raise HTTPException(status_code=404, detail=f"No financial ratio data found for '{symbol}'")

    ratios = data[0]
    return {
        "symbol": symbol.upper(),
        "current_ratio": ratios.get("currentRatio"),
        "quick_ratio": ratios.get("quickRatio"),
        "debt_equity_ratio": ratios.get("debtEquityRatio"),
        "period": ratios.get("period"),
        "date": ratios.get("date"),
    }
