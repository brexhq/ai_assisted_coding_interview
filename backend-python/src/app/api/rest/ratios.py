from fastapi import APIRouter

from ...schemas.ratio import RatioResponse
from ...services.fmp_service import get_current_ratio

router = APIRouter(prefix="/ratios", tags=["ratios"])


@router.get("/{symbol}", response_model=RatioResponse)
async def get_ratio(symbol: str):
    return await get_current_ratio(symbol)
