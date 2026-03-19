from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator
from uuid import UUID
import re

class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, description="Senha deve ter ao menos 8 caracteres")

    @field_validator('password')
    @classmethod
    def password_complexity(cls, v: str) -> str:
        if not re.search(r'[A-Z]', v):
            raise ValueError('A senha deve conter ao menos uma letra maiúscula (A)')
        if not re.search(r'[a-z]', v):
            raise ValueError('A senha deve conter ao menos uma letra minúscula (a)')
        if not re.search(r'[0-9]', v):
            raise ValueError('A senha deve conter ao menos um número (0-9)')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('A senha deve conter ao menos um caractere especial (@, !, #...)')
        return v
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: UUID
    is_active: bool = True

    model_config = ConfigDict(from_attributes=True)