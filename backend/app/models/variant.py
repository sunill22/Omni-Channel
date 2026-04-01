from sqlalchemy import Column, Integer, String, Float, ForeignKey, TIMESTAMP, TEXT
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.db import Base
import random
import string


# =========================
# SKU GENERATOR
# =========================
def generate_variant_sku():
    return "VAR-" + ''.join(
        random.choices(string.ascii_uppercase + string.digits, k=8)
    )


# =========================
# VARIANT MODEL
# =========================
class Variant(Base):
    __tablename__ = "variants"

    id = Column(Integer, primary_key=True, index=True)

    # Foreign Key
    product_id = Column(
        Integer,
        ForeignKey("product.id", ondelete="CASCADE"),
        nullable=False
    )

    # SKU
    sku = Column(
        String(100),
        unique=True,
        index=True,
        default=generate_variant_sku
    )

    # Variant details
    variant_name = Column(String(100), nullable=False)   # Size / Color
    variant_value = Column(String(100), nullable=False)  # M / L / Red

    description = Column(String(255), nullable=True)

    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0, nullable=False)

    image = Column(String(255), nullable=True)
    product = relationship("Product", back_populates="variants")
    # ✅ ADD THIS (CRITICAL FOR SHOPIFY SYNC)
    shopify_variant_id = Column(String(255), nullable=True)

    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, onupdate=func.now())

    # Relationship
    product = relationship(
        "Product",
        back_populates="variants",
        passive_deletes=True
    )