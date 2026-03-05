from backend.app.api.core.config import settings
from backend.app.api.database.session import engine
from sqlalchemy import text

async def check_health():
    db_status = "disconnected"

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception:
        db_status = "error"

    return {
        "status": "ok",
        "database": db_status,
        "environment": settings.ENVIRONMENT
    }
