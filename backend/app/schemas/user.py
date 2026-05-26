# backend/app/schemas/user.py

from pydantic import BaseModel, EmailStr
from datetime import date, datetime


# =========================
# 🔹 USER CREATE (REGISTER)
# =========================
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    contact_number: str
    password: str
    dob: date


# =========================
# 🔹 USER LOGIN
# =========================
class UserLogin(BaseModel):
    identifier: str   # 🔥 email OR phone
    password: str


# =========================
# 🔹 USER RESPONSE
# =========================
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    contact_number: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True