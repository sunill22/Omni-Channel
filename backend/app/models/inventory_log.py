from sqlalchemy import Column, Integer, String, TIMESTAMP
from sqlalchemy.sql import func
from app.database.db import Base


class InventoryLog(Base):
    __tablename__ = "inventory_logs"

    id = Column(Integer, primary_key=True, index=True)

    product_id = Column(Integer, nullable=False)
    variant_id = Column(Integer, nullable=True)

    change_type = Column(String(50))   # order / manual / sync
    quantity_change = Column(Integer)

    old_stock = Column(Integer)
    new_stock = Column(Integer)

    platform = Column(String(50))  # telegram / shopify

    created_at = Column(TIMESTAMP, server_default=func.now())