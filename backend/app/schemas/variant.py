from pydantic import BaseModel
from typing import Optional


# =========================
# 🔹 Create Variant
# =========================
class VariantCreate(BaseModel):
    product_id: int
    variant_name: str
    variant_value: str
    description: Optional[str] = None
    price: float
    stock: int                      # ✅ NEW FIELD ADDED
    image: Optional[str] = None


# =========================
# 🔹 Response Variant
# =========================
class VariantResponse(BaseModel):
    id: int
    product_id: int
    sku: str
    variant_name: Optional[str] = None
    variant_value: Optional[str] = None
    description: Optional[str] = None
    price: float
    stock: int                      # ✅ NEW FIELD ADDED
    image: Optional[str] = None

    class Config:
        from_attributes = True