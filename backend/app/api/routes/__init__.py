from fastapi import APIRouter
from backend.app.api.routes import users, health, login, protected, auth

api_router = APIRouter()

api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(login.router, prefix="/login", tags=["login"])
api_router.include_router(protected.router, prefix="/protected", tags=["protected"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])