from sqlalchemy import Column, Integer, String, Float, TIMESTAMP
from sqlalchemy.sql import func
from app.database.db import Base

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    chat_id = Column(Integer, nullable=False)

    product_id = Column(Integer, nullable=False)
    variant_id = Column(Integer, nullable=True)

    product_name = Column(String(255), nullable=False)
    variant_name = Column(String(255), nullable=True)

    price = Column(Float, nullable=False)
    quantity = Column(Integer, default=1)

    status = Column(String(50), default="pending")

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, onupdate=func.now())