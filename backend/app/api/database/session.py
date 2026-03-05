from sqlalchemy import create_engine
from backend.app.api.core.config import settings

engine = create_engine(settings.DATABASE_URL)
