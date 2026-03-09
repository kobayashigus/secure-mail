from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.dependencies.database import get_db
from backend.app.models.user import User

router = APIRouter()
@router.get("/users")
def list_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users