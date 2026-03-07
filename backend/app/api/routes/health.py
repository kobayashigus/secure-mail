from fastapi import APIRouter
from backend.app.core.health import check_health

router = APIRouter()

@router.get("/health", tags=["Health"])
async def health_check():
    return await check_health()
