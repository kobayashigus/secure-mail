from pydantic import BaseModel, EmailStr, Field
from uuid import UUID

class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, description="Senha deve ter ao menos 8 caracteres")

class UserResponse(UserBase):
    id: UUID

    class Config:
        from_attributes = True