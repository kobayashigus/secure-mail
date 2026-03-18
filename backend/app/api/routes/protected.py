from fastapi import APIRouter, Depends
from backend.app.models.user import User
from backend.app.dependencies.auth import get_current_user
from backend.app.schemas.user import UserResponse

router = APIRouter()

@router.get("/", response_model=UserResponse)
def protected_route(current_user: User = Depends(get_current_user)):
    return current_user