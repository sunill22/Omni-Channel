from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date
from sqlalchemy.sql import func
from app.database.db import Base


class User(Base):
    __tablename__ = "users"

    # =========================
    # Primary Key
    # =========================
    id = Column(Integer, primary_key=True, index=True)

    # =========================
    # Basic User Info
    # =========================
    name = Column(String(100), nullable=False)

    email = Column(String(255), unique=True, index=True, nullable=False)

    contact_number = Column(String(15), nullable=False)

    dob = Column(Date, nullable=False)

    # =========================
    # Authentication
    # =========================
    password = Column(String(255), nullable=False)

    is_verified = Column(Boolean, default=False, nullable=False)

    # =========================
    # Role Based Access Control
    # =========================
    role = Column(String(20), default="USER", nullable=False)
    """
    Possible roles:
    - SUPER_ADMIN  → Full system control
    - ADMIN        → Manage products, orders, inventory
    - USER         → Basic access
    """

    # =========================
    # OTP Verification
    # =========================
    otp = Column(String(6))

    otp_expiry = Column(DateTime(timezone=True), nullable=True)

    # =========================
    # Timestamps
    # =========================
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )