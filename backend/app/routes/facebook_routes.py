from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List

from app.database.db import get_db
from app.models.product import Product
from app.models.variant import Variant

from app.services.facebook_integration import (
    push_product_to_facebook,
    update_product_on_facebook,
    delete_product_from_facebook,
    push_bulk_products_to_facebook,
    bulk_update_products_to_facebook,
    bulk_delete_products_from_facebook
)

# =========================
# ROUTER
# =========================
router = APIRouter(
    prefix="/facebook",
    tags=["Facebook"]
)

# =========================
# SCHEMAS
# =========================
class BulkFacebookPush(BaseModel):
    product_ids: List[int]


class BulkFacebookUpdate(BaseModel):
    product_ids: List[int]


class BulkFacebookDelete(BaseModel):
    product_ids: List[int]


# =========================
# PUSH SINGLE PRODUCT
# =========================
@router.post("/push/{product_id}")
def push_product(
    product_id: int,
    db: Session = Depends(get_db)
):

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    variants = db.query(Variant).filter(
        Variant.product_id == product.id
    ).all()

    if not variants:
        raise HTTPException(
            status_code=400,
            detail="No variants found"
        )

    try:

        response = push_product_to_facebook(
            product,
            variants
        )

        # ✅ MARK AS SYNCED
        product.facebook_synced = True
        db.commit()
        db.refresh(product)

        return {
            "message": "Product pushed to Facebook",
            "facebook_synced": product.facebook_synced,
            "response": response
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================
# UPDATE SINGLE PRODUCT
# =========================
@router.put("/update/{product_id}")
def update_product(
    product_id: int,
    db: Session = Depends(get_db)
):

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    variants = db.query(Variant).filter(
        Variant.product_id == product_id
    ).all()

    if not variants:
        raise HTTPException(
            status_code=400,
            detail="No variants found"
        )

    try:

        response = update_product_on_facebook(
            product,
            variants
        )

        # ✅ KEEP SYNC STATUS TRUE
        product.facebook_synced = True
        db.commit()
        db.refresh(product)

        return {
            "message": "Product updated on Facebook",
            "facebook_synced": product.facebook_synced,
            "response": response
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================
# DELETE SINGLE PRODUCT
# =========================
@router.post("/delete/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    variants = db.query(Variant).filter(
        Variant.product_id == product_id
    ).all()

    if not variants:
        raise HTTPException(
            status_code=400,
            detail="No variants found"
        )

    try:

        response = delete_product_from_facebook(
            product,
            variants
        )

        # ✅ MARK AS NOT SYNCED
        product.facebook_synced = False
        db.commit()
        db.refresh(product)

        return {
            "message": "Product deleted from Facebook",
            "facebook_synced": product.facebook_synced,
            "response": response
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================
# BULK PUSH
# =========================
@router.post("/push-multiple")
def bulk_push(
    data: BulkFacebookPush,
    db: Session = Depends(get_db)
):

    results = []

    for product_id in data.product_ids:

        product = db.query(Product).filter(
            Product.id == product_id
        ).first()

        variants = db.query(Variant).filter(
            Variant.product_id == product_id
        ).all()

        if not product or not variants:

            results.append({
                "product_id": product_id,
                "error": "Missing product or variants"
            })

            continue

        try:

            response = push_product_to_facebook(
                product,
                variants
            )

            # ✅ MARK AS SYNCED
            product.facebook_synced = True
            db.commit()

            results.append({
                "product_id": product_id,
                "response": response
            })

        except Exception as e:

            results.append({
                "product_id": product_id,
                "error": str(e)
            })

    return {
        "message": "Bulk push completed",
        "results": results
    }


# =========================
# BULK UPDATE
# =========================
@router.put("/bulk-update")
def bulk_update_facebook(
    data: BulkFacebookUpdate,
    db: Session = Depends(get_db)
):

    results = []

    for product_id in data.product_ids:

        product = db.query(Product).filter(
            Product.id == product_id
        ).first()

        if not product:
            continue

        variants = db.query(Variant).filter(
            Variant.product_id == product.id
        ).all()

        if not variants:
            continue

        try:

            response = update_product_on_facebook(
                product,
                variants
            )

            # ✅ KEEP SYNCED
            product.facebook_synced = True
            db.commit()

            results.append({
                "product_id": product.id,
                "facebook_synced": True,
                "response": response
            })

        except Exception as e:

            results.append({
                "product_id": product.id,
                "error": str(e)
            })

    return {
        "message": "Bulk update completed",
        "results": results
    }


# =========================
# BULK DELETE
# =========================
@router.post("/bulk-delete")
def bulk_delete_facebook(
    data: BulkFacebookDelete,
    db: Session = Depends(get_db)
):

    results = []

    for product_id in data.product_ids:

        product = db.query(Product).filter(
            Product.id == product_id
        ).first()

        if not product:
            continue

        variants = db.query(Variant).filter(
            Variant.product_id == product.id
        ).all()

        if not variants:
            continue

        try:

            response = delete_product_from_facebook(
                product,
                variants
            )

            # ✅ MARK AS NOT SYNCED
            product.facebook_synced = False
            db.commit()

            results.append({
                "product_id": product.id,
                "facebook_synced": False,
                "response": response
            })

        except Exception as e:

            results.append({
                "product_id": product.id,
                "error": str(e)
            })

    return {
        "message": "Bulk delete completed",
        "results": results
    }