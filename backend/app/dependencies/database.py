from sqlalchemy.orm import Session
from backend.app.database.session import SessionLocal
from backend.app.core.logger import logger

def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"ERRO DE BANCO DE DADOS: {str(e)}")
        raise
    finally:
        db.close()