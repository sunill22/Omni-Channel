from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt

from app.database.db import SessionLocal
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin
from app.schemas.otp import OTPVerify
from app.utils.otp import generate_otp
from app.utils.email import send_otp_email
from app.utils.auth import get_current_user   # 👈 ADD THIS IMPORT

# =========================
# JWT CONFIG
# =========================
SECRET_KEY = "supersecretkey123"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

router = APIRouter()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# =========================
# DATABASE DEPENDENCY
# =========================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =========================
# PASSWORD HELPERS
# =========================
def hash_password(password: str):
    return pwd_context.hash(password)


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


# =========================
# CREATE ACCESS TOKEN
# =========================
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


# =========================
# REGISTER API
# =========================
@router.post("/register")
async def register(user: UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == user.email).first()

    if existing_user and existing_user.is_verified:
        raise HTTPException(status_code=400, detail="Email already registered")

    if existing_user and not existing_user.is_verified:
        otp = generate_otp()
        hashed_otp = hash_password(otp)
        expiry_time = datetime.utcnow() + timedelta(minutes=10)

        existing_user.otp = hashed_otp
        existing_user.otp_expiry = expiry_time
        db.commit()

        await send_otp_email(existing_user.email, otp)
        return {"message": "OTP resent to your email"}

    hashed_password = hash_password(user.password)

    otp = generate_otp()
    hashed_otp = hash_password(otp)
    expiry_time = datetime.utcnow() + timedelta(minutes=5)

    new_user = User(
        name=user.name,
        email=user.email,
        contact_number=user.contact_number,
        password=hashed_password,
        dob=user.dob,
        role="USER",
        otp=hashed_otp,
        otp_expiry=expiry_time,
        is_verified=False,
    )

    db.add(new_user)
    db.commit()

    await send_otp_email(user.email, otp)

    return {"message": "OTP sent to your email"}


# =========================
# VERIFY OTP API
# =========================
@router.post("/verify-otp")
async def verify_otp(data: OTPVerify, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.email == data.email).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.is_verified:
        raise HTTPException(status_code=400, detail="User already verified")

    if not user.otp or not user.otp_expiry:
        raise HTTPException(status_code=400, detail="OTP not found")

    if user.otp_expiry < datetime.utcnow():
        raise HTTPException(status_code=400, detail="OTP expired")

    if not verify_password(data.otp, user.otp):
        raise HTTPException(status_code=400, detail="Invalid OTP")

    user.is_verified = True
    user.otp = None
    user.otp_expiry = None

    db.commit()

    return {"message": "Account verified successfully"}


# =========================
# LOGIN API (🔥 FIXED)
# =========================
from sqlalchemy import or_

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):

    # 🔥 NORMALIZE IDENTIFIER
    identifier = user.identifier.strip()

    # If phone number (10 digits), add country code
    if identifier.isdigit() and len(identifier) == 10:
        identifier_with_code = "91" + identifier
    else:
        identifier_with_code = identifier

    # 🔥 UPDATED QUERY (handles both formats)
    db_user = db.query(User).filter(
        or_(
            User.email == identifier,
            User.contact_number == identifier,
            User.contact_number == identifier_with_code
        )
    ).first()

    # 🔍 DEBUG LOGS (IMPORTANT)
    print("USER FOUND:", db_user is not None)

    if db_user:
        print("IS VERIFIED:", db_user.is_verified)
        print("ENTERED PASSWORD:", user.password)
        print("STORED HASH:", db_user.password)
        print("CONTACT IN DB:", db_user.contact_number)

    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid email/phone or password")

    # 🔥 PASSWORD CHECK (SAFE)
    if db_user.password.startswith("$2b$"):
        valid_password = verify_password(user.password, db_user.password)
    else:
        valid_password = user.password == db_user.password

    print("PASSWORD MATCH:", valid_password)

    if not valid_password:
        raise HTTPException(status_code=401, detail="Invalid email/phone or password")

    if not db_user.is_verified:
        raise HTTPException(status_code=403, detail="Please verify your email first")

    access_token = create_access_token(
        data={
            "sub": db_user.email,
            "role": db_user.role
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": db_user.id,
            "name": db_user.name,
            "email": db_user.email,
            "contact_number": db_user.contact_number,
            "role": db_user.role
        }
    }
from fastapi import Depends
from sqlalchemy.orm import Session
from app.database.db import SessionLocal
from app.models.user import User

# GET ALL USERS (ADMIN ONLY)
@router.get("/users")
def get_users(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)  # 👈 ADD THIS
):

    # 🔐 ROLE CHECK
    if current_user.role not in ["ADMIN", "SUPER_ADMIN"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    users = db.query(User).all()

    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "contact_number": u.contact_number,
            "dob": u.dob,
            "role": u.role
        }
        for u in users
    ]