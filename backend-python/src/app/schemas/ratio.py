from typing import Optional

from pydantic import BaseModel


class RatioResponse(BaseModel):
    symbol: str
    current_ratio: Optional[float] = None
    quick_ratio: Optional[float] = None
    debt_equity_ratio: Optional[float] = None
    period: Optional[str] = None
    date: Optional[str] = None
