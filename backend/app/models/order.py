from sqlalchemy import Column, Integer, String, Float, TIMESTAMP
from sqlalchemy.sql import func
from app.database.db import Base

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    platform = Column(String(50), default="shopify")
    platform_order_id = Column(String(100), nullable=True)

    customer_name = Column(String(255), nullable=True)
    customer_email = Column(String(255), nullable=True)
    customer_phone = Column(String(50), nullable=True)

    payment_method = Column(String(50), nullable=True)
    payment_status = Column(String(50), nullable=True)

    chat_id = Column(Integer, nullable=True)

    # 🔥 MAKE THESE SAFE
    product_id = Column(Integer, nullable=True)
    variant_id = Column(Integer, nullable=True)

    product_name = Column(String(255), nullable=True)
    variant_name = Column(String(255), nullable=True)

    price = Column(Float, nullable=True)
    quantity = Column(Integer, default=1)

    total_price = Column(Float, nullable=True)

    status = Column(String(50), default="pending")

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, onupdate=func.now())