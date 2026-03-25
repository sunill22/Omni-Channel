from pydantic import BaseModel, EmailStr

# =========================
# 🔹 OTP SCHEMA
# =========================

class OTPVerify(BaseModel):
    email: EmailStr
    otp: str