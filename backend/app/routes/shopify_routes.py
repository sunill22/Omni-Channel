from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from pydantic import BaseModel
from typing import List, Optional
import os
import requests

from app.database.db import SessionLocal
from app.models.product import Product
from shopify_integration import (
    create_shopify_product,
    create_shopify_variant,
    upload_variant_image,
    set_inventory,
    get_headers,
    SHOP_URL,
    API_VERSION
)

router = APIRouter()


# =========================
# DATABASE SESSION
# =========================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =========================
# SCHEMAS
# =========================
class PushRequest(BaseModel):
    platforms: Optional[List[str]] = []


class BulkIdsRequest(BaseModel):
    product_ids: List[int]


# =========================
# HELPER: CLEAN IMAGE PATH
# =========================
def get_local_image_path(image_url: str):

    if not image_url:
        return None

    path = image_url

    if "http://127.0.0.1:8000/" in path:
        path = path.replace("http://127.0.0.1:8000/", "")

    if path.startswith("/"):
        path = path[1:]

    full_path = os.path.join(os.getcwd(), path)

    if os.path.exists(full_path):
        return full_path

    return None


# =========================
# UPDATE DEFAULT VARIANT
# =========================
def update_default_variant(default_variant_id, price, sku):

    url = f"{SHOP_URL}/admin/api/{API_VERSION}/variants/{default_variant_id}.json"

    payload = {
        "variant": {
            "id": default_variant_id,
            "price": str(price),
            "sku": sku,
            "inventory_management": "shopify"
        }
    }

    requests.put(url, headers=get_headers(), json=payload)


@router.post("/shopify/push/{product_id}")
def push_product_to_shopify(
    product_id: int,
    payload: PushRequest,
    db: Session = Depends(get_db)
):

    image_id = None
    platforms = payload.platforms or []

    product = db.query(Product)\
        .options(joinedload(Product.variants))\
        .filter(Product.id == product_id)\
        .first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if product.shopify_product_id:
        return {
            "message": "Product already synced",
            "shopify_product_id": product.shopify_product_id
        }

    if not product.variants:
        raise HTTPException(status_code=400, detail="Product has no variants")

    image_url = product.image_url
    first_variant = product.variants[0]

    response = create_shopify_product(
        title=product.name,
        description=product.description or "",
        first_variant_value=first_variant.variant_value,
        vendor="Prime Basket Store",
        product_type=product.category or "General",
        image_url=image_url
    )

    if response["status_code"] not in [200, 201]:
        raise HTTPException(status_code=400, detail=response["response"])

    product_data = response["response"]["product"]
    shopify_id = product_data["id"]

    product.shopify_product_id = shopify_id
    db.commit()

    default_variant = product_data["variants"][0]

    first_variant.shopify_variant_id = str(default_variant["id"])
    db.commit()

    update_default_variant(
        default_variant["id"],
        first_variant.price,
        first_variant.sku
    )

    set_inventory(
        default_variant["inventory_item_id"],
        first_variant.stock
    )

    # FIRST VARIANT IMAGE
    if first_variant.image:
        img_url = f"{SHOP_URL}/admin/api/{API_VERSION}/products/{shopify_id}/images.json"

        res = requests.post(
            img_url,
            headers=get_headers(),
            json={
                "image": {
                    "src": first_variant.image,
                    "variant_ids": [default_variant["id"]]
                }
            }
        )

        print("First Variant Image:", res.json())

    # CREATE REMAINING VARIANTS
    updated_variants = []

    for v in product.variants[1:]:

        variant_res = create_shopify_variant(
            shopify_product_id=shopify_id,
            price=v.price,
            stock=v.stock,
            sku=v.sku,
            option1=v.variant_value
        )

        if variant_res["status_code"] not in [200, 201]:
            print("Variant failed:", variant_res["response"])
            continue

        variant_data = variant_res["response"]["variant"]
        shopify_variant_id = variant_data.get("id")

        updated_variants.append((v, shopify_variant_id))

        if v.image:
            img_url = f"{SHOP_URL}/admin/api/{API_VERSION}/products/{shopify_id}/images.json"

            requests.post(
                img_url,
                headers=get_headers(),
                json={
                    "image": {
                        "src": v.image,
                        "variant_ids": [shopify_variant_id]
                    }
                }
            )

    for db_variant, shopify_vid in updated_variants:
        db_variant.shopify_variant_id = str(shopify_vid)

    db.commit()
    db.refresh(product)

    return {
        "message": "Product + variants synced successfully",
        "shopify_product_id": shopify_id
    }


# =========================
# PUSH MULTIPLE PRODUCTS
# =========================
@router.post("/shopify/push-multiple")
def push_multiple_products(
    payload: BulkIdsRequest,
    db: Session = Depends(get_db)
):

    results = []

    for product_id in payload.product_ids:

        product = db.query(Product)\
            .options(joinedload(Product.variants))\
            .filter(Product.id == product_id)\
            .first()

        if not product:
            results.append({"product_id": product_id, "status": "failed"})
            continue

        if product.shopify_product_id:
            results.append({"product_id": product_id, "status": "skipped"})
            continue

        if not product.variants:
            results.append({"product_id": product_id, "status": "failed"})
            continue

        image_url = product.image_url
        first_variant = product.variants[0]

        response = create_shopify_product(
            title=product.name,
            description=product.description or "",
            first_variant_value=first_variant.variant_value,
            vendor="Prime Basket Store",
            product_type=product.category or "General",
            image_url=image_url
        )

        if response["status_code"] not in [200, 201]:
            continue

        product_data = response["response"]["product"]
        shopify_id = product_data["id"]

        product.shopify_product_id = shopify_id
        db.commit()

        default_variant = product_data["variants"][0]

        first_variant.shopify_variant_id = str(default_variant["id"])
        db.commit()

        update_default_variant(
            default_variant["id"],
            first_variant.price,
            first_variant.sku
        )

        set_inventory(
            default_variant["inventory_item_id"],
            first_variant.stock
        )

        if first_variant.image:
            img_url = f"{SHOP_URL}/admin/api/{API_VERSION}/products/{shopify_id}/images.json"

            requests.post(img_url, headers=get_headers(), json={
                "image": {
                    "src": first_variant.image,
                    "variant_ids": [default_variant["id"]]
                }
            })

        for v in product.variants[1:]:

            variant_res = create_shopify_variant(
                shopify_product_id=shopify_id,
                price=v.price,
                stock=v.stock,
                sku=v.sku,
                option1=v.variant_value
            )

            if variant_res["status_code"] not in [200, 201]:
                continue

            variant_data = variant_res["response"]["variant"]

            v.shopify_variant_id = str(variant_data["id"])
            db.commit()

            if v.image:
                img_url = f"{SHOP_URL}/admin/api/{API_VERSION}/products/{shopify_id}/images.json"

                requests.post(img_url, headers=get_headers(), json={
                    "image": {
                        "src": v.image,
                        "variant_ids": [variant_data["id"]]
                    }
                })

        results.append({"product_id": product.id, "status": "success"})

    return {"message": "Bulk product sync completed", "results": results}


# =========================
# DELETE
# =========================
@router.delete("/shopify/delete")
def delete_shopify_products(payload: BulkIdsRequest, db: Session = Depends(get_db)):

    deleted = []
    failed = []

    for pid in payload.product_ids:

        product = db.query(Product).filter(Product.id == pid).first()

        if not product or not product.shopify_product_id:
            failed.append({"id": pid})
            continue

        url = f"{SHOP_URL}/admin/api/{API_VERSION}/products/{product.shopify_product_id}.json"

        response = requests.delete(url, headers=get_headers())

        if response.status_code == 200:
            product.shopify_product_id = None
            deleted.append(pid)
        else:
            failed.append({"id": pid})

    db.commit()

    return {"deleted": deleted, "failed": failed}


# =========================
# UPDATE BULK (🔥 FULL FIX)
# =========================
@router.put("/shopify/update")
def update_shopify_products(payload: BulkIdsRequest, db: Session = Depends(get_db)):

    updated = []
    failed = []

    for pid in payload.product_ids:

        product = db.query(Product)\
            .options(joinedload(Product.variants))\
            .filter(Product.id == pid)\
            .first()

        if not product:
            failed.append({"id": pid, "reason": "Product not found"})
            continue

        if not product.shopify_product_id:
            failed.append({"id": pid, "reason": "Not synced"})
            continue

        try:
            # =========================
            # UPDATE PRODUCT (NO IMAGE HERE ❌)
            # =========================
            product_url = f"{SHOP_URL}/admin/api/{API_VERSION}/products/{product.shopify_product_id}.json"

            requests.put(product_url, headers=get_headers(), json={
                "product": {
                    "id": product.shopify_product_id,
                    "title": product.name,
                    "body_html": product.description or "",
                    "product_type": product.category or "General",
                    "vendor": "Prime Basket Store"
                }
            })

            # =========================
            # GET LOCATION (for inventory)
            # =========================
            location_res = requests.get(
                f"{SHOP_URL}/admin/api/{API_VERSION}/locations.json",
                headers=get_headers()
            )

            location_id = location_res.json()["locations"][0]["id"]

            # =========================
# 🔥 FIX VARIANT IMAGE + PRICE + STOCK (FINAL)
# =========================
for variant in product.variants:

    if not variant.shopify_variant_id:
        continue

    # =========================
    # UPDATE PRICE
    # =========================
    requests.put(
        f"{SHOP_URL}/admin/api/{API_VERSION}/variants/{variant.shopify_variant_id}.json",
        headers=get_headers(),
        json={
            "variant": {
                "id": variant.shopify_variant_id,
                "price": str(variant.price)
            }
        }
    )

    # =========================
    # UPDATE INVENTORY (🔥 IMPORTANT)
    # =========================
    inv_res = requests.get(
        f"{SHOP_URL}/admin/api/{API_VERSION}/variants/{variant.shopify_variant_id}.json",
        headers=get_headers()
    )

    if inv_res.status_code == 200:
        inventory_item_id = inv_res.json()["variant"]["inventory_item_id"]

        # enable tracking
        requests.put(
            f"{SHOP_URL}/admin/api/{API_VERSION}/inventory_items/{inventory_item_id}.json",
            headers=get_headers(),
            json={
                "inventory_item": {
                    "id": inventory_item_id,
                    "tracked": True
                }
            }
        )

        # set stock
        requests.post(
            f"{SHOP_URL}/admin/api/{API_VERSION}/inventory_levels/set.json",
            headers=get_headers(),
            json={
                "location_id": 1,  # ⚠️ replace with real location_id if needed
                "inventory_item_id": inventory_item_id,
                "available": variant.stock
            }
        )

    # =========================
    # 🔥 FIX VARIANT IMAGE (NO DUPLICATE)
    # =========================
    if variant.image:

        # STEP 1: GET EXISTING IMAGES
        img_list_res = requests.get(
            f"{SHOP_URL}/admin/api/{API_VERSION}/products/{product.shopify_product_id}/images.json",
            headers=get_headers()
        )

        existing_images = img_list_res.json().get("images", [])

        image_id = None

        # STEP 2: CHECK IF IMAGE ALREADY EXISTS
        for img in existing_images:
            if img.get("src") == variant.image:
                image_id = img.get("id")
                break

        # STEP 3: IF NOT EXISTS → UPLOAD
        if not image_id:
            img_res = requests.post(
                f"{SHOP_URL}/admin/api/{API_VERSION}/products/{product.shopify_product_id}/images.json",
                headers=get_headers(),
                json={
                    "image": {
                        "src": variant.image
                    }
                }
            )

            if img_res.status_code in [200, 201]:
                image_id = img_res.json()["image"]["id"]

        # STEP 4: LINK IMAGE TO VARIANT (🔥 MOST IMPORTANT)
        if image_id:
            requests.put(
                f"{SHOP_URL}/admin/api/{API_VERSION}/products/{product.shopify_product_id}/images/{image_id}.json",
                headers=get_headers(),
                json={
                    "image": {
                        "id": image_id,
                        "variant_ids": [variant.shopify_variant_id]
                    }
                }
            )