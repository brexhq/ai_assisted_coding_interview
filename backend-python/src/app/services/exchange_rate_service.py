import httpx
from fastapi import HTTPException

EXCHANGE_RATE_API_URL = "https://open.er-api.com/v6/latest"


async def get_exchange_rate(from_currency: str, to_currency: str) -> float:
    """Fetch a real-time exchange rate from ExchangeRate-API. No API key needed."""
    from_curr = from_currency.upper()
    to_curr = to_currency.upper()

    url = f"{EXCHANGE_RATE_API_URL}/{from_curr}"

    async with httpx.AsyncClient() as client:
        resp = await client.get(url, timeout=10.0)

    if resp.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to fetch exchange rate for {from_curr}/{to_curr}",
        )

    data = resp.json()

    if data.get("result") != "success":
        raise HTTPException(
            status_code=502,
            detail=f"Failed to fetch exchange rate for {from_curr}/{to_curr}",
        )

    rate = data.get("rates", {}).get(to_curr)
    if rate is None:
        raise HTTPException(
            status_code=404,
            detail=f"Exchange rate not found for {from_curr}/{to_curr}",
        )

    return float(rate)
