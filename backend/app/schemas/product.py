from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from .variant import VariantResponse   # Import variant schema


# =========================
# 🔹 PRODUCT BASE
# =========================
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    brand: Optional[str] = None
    category: Optional[str] = None
    price: Decimal
    stock: int
    image_url: Optional[str] = None

    # ✅ NEW: platforms field to support multi-selection
    platforms: Optional[List[str]] = []


# =========================
# 🔹 CREATE PRODUCT
# =========================
class ProductCreate(ProductBase):
    pass


# =========================
# 🔹 UPDATE PRODUCT
# =========================
class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    brand: Optional[str] = None
    category: Optional[str] = None
    price: Optional[Decimal] = None
    stock: Optional[int] = None
    image_url: Optional[str] = None
    # ✅ NEW: allow updating platforms
    platforms: Optional[List[str]] = []


# =========================
# 🔹 PRODUCT RESPONSE
# =========================
class ProductResponse(ProductBase):
    id: int
    sku: str
    created_at: datetime
    variants: List[VariantResponse] = []

    # 🔥🔥🔥 ADD THESE TWO LINES ONLY
    sync_status: Optional[str] = None
    last_synced_at: Optional[datetime] = None

    class Config:
        from_attributes = True