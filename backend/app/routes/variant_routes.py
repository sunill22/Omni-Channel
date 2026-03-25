from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File, Form
from sqlalchemy.orm import Session
from datetime import datetime
import json

from app.database.db import SessionLocal
from app.models.variant import Variant
from app.models.product import Product
from app.models.platform_sync_logs import PlatformSyncLog
from app.schemas.variant import VariantResponse

# ✅ IMPORT CLOUDINARY HELPER
from app.utils.cloudinary import upload_image

router = APIRouter(
    prefix="",   # ✅ ensure routes visible
    tags=["Variants"]  # ✅ IMPORTANT → shows in Swagger
)

# =========================
# 🔹 Database Dependency
# =========================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =========================
# 🔹 Create Variant
# =========================
@router.post("/variants", response_model=VariantResponse)
def create_variant(
    request: Request,
    product_id: int = Form(...),
    variant_name: str = Form(...),
    variant_value: str = Form(...),
    price: float = Form(...),
    stock: int = Form(...),
    description: str = Form(None),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if not product.sku:
        raise HTTPException(status_code=400, detail="Product SKU not found.")

    existing_variant = db.query(Variant).filter(
        Variant.product_id == product_id,
        Variant.variant_value == variant_value
    ).first()

    if existing_variant:
        raise HTTPException(
            status_code=400,
            detail=f"Variant '{variant_value}' already exists"
        )

    existing_variants = db.query(Variant).filter(
        Variant.product_id == product_id
    ).all()

    variant_number = len(existing_variants) + 1
    variant_sku = f"{product.sku}-{variant_number}"

    # ✅ CLOUDINARY
    image_url = None
    if image:
        try:
            image_url = upload_image(image)
            print("CLOUDINARY URL:", image_url)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Image upload failed: {str(e)}")

    new_variant = Variant(
        product_id=product_id,
        sku=variant_sku,
        variant_name=variant_name,
        variant_value=variant_value,
        description=description or product.description,
        price=price,
        stock=stock,
        image=image_url
    )

    db.add(new_variant)
    db.commit()
    db.refresh(new_variant)

    # ✅ LOG
    try:
        log = PlatformSyncLog(
            product_id=new_variant.product_id,
            platform_id=1,
            platform_product_id=None,
            platform_variant_id=None,
            sync_status="variant_created",
            last_sync_at=datetime.utcnow(),
            last_success_at=None,
            error_message=None,
            request_payload=json.dumps({
                "variant_name": variant_name,
                "variant_value": variant_value,
                "price": price,
                "stock": stock,
                "sku": variant_sku
            }),
            response_payload=json.dumps({
                "message": "Variant created locally"
            })
        )

        db.add(log)
        db.commit()

    except Exception as e:
        print("VARIANT LOG ERROR:", str(e))

    return new_variant


# =========================
# 🔹 Get Variants by Product
# =========================
@router.get("/variants/product/{product_id}", response_model=List[VariantResponse])
def get_variants_by_product(
    product_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    variants = db.query(Variant).filter(
        Variant.product_id == product_id
    ).order_by(Variant.id).all()

    return variants


# =========================
# 🔹 Get Single Variant
# =========================
@router.get("/variants/{variant_id}", response_model=VariantResponse)
def get_variant(
    variant_id: int,
    db: Session = Depends(get_db)
):
    variant = db.query(Variant).filter(Variant.id == variant_id).first()

    if not variant:
        raise HTTPException(status_code=404, detail="Variant not found")

    return variant


# =========================
# 🔹 Update Variant
# =========================
@router.put("/variants/{variant_id}", response_model=VariantResponse)
def update_variant(
    variant_id: int,
    variant_name: str = Form(None),
    variant_value: str = Form(None),
    price: float = Form(None),
    stock: int = Form(None),
    description: str = Form(None),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    variant = db.query(Variant).filter(Variant.id == variant_id).first()

    if not variant:
        raise HTTPException(status_code=404, detail="Variant not found")

    if variant_name:
        variant.variant_name = variant_name
    if variant_value:
        variant.variant_value = variant_value
    if price is not None:
        variant.price = price
    if stock is not None:
        variant.stock = stock
    if description:
        variant.description = description

    # ✅ CLOUDINARY UPDATE
    if image:
        try:
            variant.image = upload_image(image)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Image upload failed: {str(e)}")

    db.commit()
    db.refresh(variant)

    return variant


# =========================
# 🔹 Delete Variant
# =========================
@router.delete("/variants/{variant_id}")
def delete_variant(
    variant_id: int,
    db: Session = Depends(get_db)
):
    variant = db.query(Variant).filter(Variant.id == variant_id).first()

    if not variant:
        raise HTTPException(status_code=404, detail="Variant not found")

    db.delete(variant)
    db.commit()

    return {"message": "Variant deleted successfully"}