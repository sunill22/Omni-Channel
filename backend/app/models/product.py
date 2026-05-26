from sqlalchemy import Column, Integer, String, Text, DECIMAL, TIMESTAMP,FLOAT, DateTime
from sqlalchemy.dialects.sqlite import JSON  # works for SQLite (safe default)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.db import Base


class Product(Base):
    __tablename__ = "product"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    brand = Column(String(255), nullable=True)
    category = Column(String(255), nullable=True)

    sku = Column(String(100), unique=True, nullable=True)

    shopify_product_id = Column(String, nullable=True)

    image_url = Column(String(255), nullable=True)

    price = Column(DECIMAL(10, 2), nullable=False, default=0)
    stock = Column(Integer, nullable=False, default=0)
    variants = relationship(
        "Variant",
        back_populates="product",
        cascade="all, delete",
        passive_deletes=True
    )
    telegram_message_id = Column(String(100), nullable=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # ✅ FIX: platforms stored as JSON (multi-select support)
    platforms = Column(JSON, default=list, nullable=True)

    created_at = Column(TIMESTAMP, server_default=func.now())

    # =========================
    # RELATIONSHIPS
    # =========================
    variants = relationship(
        "Variant",
        back_populates="product",
        cascade="all, delete",
        passive_deletes=True
    )