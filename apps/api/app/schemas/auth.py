from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.enums import UserRole


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=3, max_length=160)
    email: EmailStr
    dni: str = Field(min_length=7, max_length=32)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    full_name: str
    email: EmailStr
    dni: str
    role: UserRole
    created_at: datetime


class AuthenticatedUserResponse(BaseModel):
    user: UserRead
