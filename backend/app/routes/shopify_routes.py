from fastapi import APIRouter, Depends, HTTPException, Request, Body
from sqlalchemy.orm import Session, joinedload
from pydantic import BaseModel
from typing import List, Optional
import os
import requests

from app.database.db import SessionLocal, get_db
from app.models.product import Product
from app.models.variant import Variant
from shopify_integration import (
    create_shopify_product,
    create_shopify_variant,
    upload_variant_image,
    set_inventory,
    get_headers,
    SHOP_URL,
    API_VERSION
)

router = APIRouter(prefix="/shopify", tags=["Shopify"])

BASE_URL = "http://127.0.0.1:8000"

def make_full_url(image_path: str):
    if not image_path:
        return None

    if image_path.startswith("http"):
        return image_path

    return f"{BASE_URL}/{image_path.lstrip('/')}"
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

class LineItem(BaseModel):
    sku: Optional[str] = None
    variant_id: Optional[int] = None
    quantity: Optional[int] = 1


class Customer(BaseModel):
    first_name: Optional[str] = None


class ShopifyOrderWebhook(BaseModel):
    id: Optional[int] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    financial_status: Optional[str] = None

    gateway: Optional[str] = None   # ✅ ADD = None

    payment_gateway_names: Optional[List[str]] = []

    customer: Optional[Customer] = None
    line_items: List[LineItem]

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


# =========================
# PUSH PRODUCT TO SHOPIFY (FINAL FIXED)
# =========================
@router.post("/shopify/push/{product_id}")
def push_product_to_shopify(
    product_id: int,
    payload: PushRequest,
    db: Session = Depends(get_db)
):

    from datetime import datetime
    from app.models.platform_sync_logs import PlatformSyncLog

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

    # =========================
    # ❗ NEW: DUPLICATE CHECK
    # =========================
    unique_values = set()
    for v in product.variants:
        val = str(v.variant_value).strip().lower()
        if val in unique_values:
            raise HTTPException(
                status_code=400,
                detail=f"Duplicate variant value found: {val}"
            )
        unique_values.add(val)

    image_url = product.image_url
    first_variant = product.variants[0]

    # =========================
    # CREATE PRODUCT
    # =========================
    response = create_shopify_product(
        title=product.name,
        description=product.description or "",
        first_variant_value=first_variant.variant_value,
        vendor="Prime Basket Store",
        product_type=product.category or "General",
        image_url=image_url
    )

    if response["status_code"] not in [200, 201]:

        db.add(PlatformSyncLog(
            product_id=product.id,
            platform_id=1,
            sync_status="failed",
            last_sync_at=datetime.utcnow(),
            error_message=str(response)
        ))
        db.commit()

        raise HTTPException(status_code=400, detail=response["response"])

    product_data = response["response"]["product"]
    shopify_id = product_data["id"]

    product.shopify_product_id = shopify_id
    db.commit()

    # =========================
    # DEFAULT VARIANT FIX
    # =========================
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

    # =========================
    # DEFAULT VARIANT IMAGE
    # =========================
    if first_variant.image:
        image_src = first_variant.image

        if "http" not in image_src:
            image_src = f"http://127.0.0.1:8000/{image_src.lstrip('/')}"

        requests.post(
            f"{SHOP_URL}/admin/api/{API_VERSION}/products/{shopify_id}/images.json",
            headers=get_headers(),
            json={
                "image": {
                    "src": image_src,
                    "variant_ids": [default_variant["id"]]
                }
            }
        )

    # =========================
    # 🔥 FIXED VARIANT LOOP (FINAL)
    # =========================
    seen_values = set()

    for v in product.variants:

        value = str(v.variant_value).strip().lower()

        # ❌ skip first variant (already created by Shopify)
        if v.id == first_variant.id:
            seen_values.add(value)
            continue

        # ❌ skip duplicates
        if value in seen_values:
            print("⚠️ Skipping duplicate:", value)
            continue

        seen_values.add(value)

        print("🚀 Creating variant:", value)

        variant_res = create_shopify_variant(
            shopify_product_id=shopify_id,
            price=v.price,
            stock=v.stock,
            sku=v.sku,
            option1=value
        )

        if variant_res["status_code"] not in [200, 201]:
            print("❌ Variant creation failed:", variant_res)
            continue

        # ✅ SAFE DEFINE
        variant_data = variant_res["response"].get("variant")

        if not variant_data:
            print("❌ No variant data returned")
            continue

        # =========================
        # SAVE VARIANT ID
        # =========================
        v.shopify_variant_id = str(variant_data.get("id"))
        db.commit()

        print("✅ Variant Created:", v.shopify_variant_id)

        # =========================
        # INVENTORY
        # =========================
        try:
            inventory_item_id = variant_data.get("inventory_item_id")

            if inventory_item_id:
                set_inventory(
                    inventory_item_id,
                    v.stock
                )
        except Exception as e:
            print("⚠️ Inventory error:", e)

        # =========================
        # IMAGE (FINAL FIX)
        # =========================
        if v.image:

            image_src = v.image

            # ✅ convert local → public URL
            if "http" not in image_src:
                image_src = f"http://127.0.0.1:8000/{image_src.lstrip('/')}"

            print("🖼️ Uploading image:", image_src)

            try:
                img_res = requests.post(
                    f"{SHOP_URL}/admin/api/{API_VERSION}/products/{product.shopify_product_id}/images.json",
                    headers=get_headers(),
                    json={
                        "image": {
                            "src": image_src
                        }
                    }
                )

                if img_res.status_code in [200, 201]:
                    image_id = img_res.json()["image"]["id"]

                    # ✅ FIX: use variant.shopify_variant_id
                    requests.put(
    f"{SHOP_URL}/admin/api/{API_VERSION}/products/{product.shopify_product_id}/images/{image_id}.json",
    headers=get_headers(),
    json={
        "image": {
            "id": image_id,
            "variant_ids": [v.shopify_variant_id]  # ✅ CORRECT
        }
    }
)

            except Exception as e:
                print("⚠️ Image upload/link failed:", e)

    # ✅ SAFE (NO variant_data here)
    db.refresh(product)

    # =========================
    # SUCCESS LOG
    # =========================
    try:
        sync_log = PlatformSyncLog(
            product_id=product.id,
            platform_id=1,
            sync_status="success",
            last_sync_at=datetime.utcnow(),
            last_success_at=datetime.utcnow()
        )
        db.add(sync_log)
        db.commit()
    except Exception as e:
        print("LOG ERROR:", e)

    return {
        "message": "Product + variants synced successfully",
        "shopify_product_id": shopify_id
    }


# =========================
# PUSH MULTIPLE PRODUCTS
# =========================
@router.post("/push-multiple")
def push_multiple_products(
    payload: BulkIdsRequest,
    db: Session = Depends(get_db)
):

    from datetime import datetime
    from app.models.platform_sync_logs import PlatformSyncLog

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

            # 🔥 FAILED LOG
            db.add(PlatformSyncLog(
                product_id=product_id,
                platform_id=1,
                sync_status="failed",
                last_sync_at=datetime.utcnow(),
                error_message=str(response)
            ))
            db.commit()

            results.append({"product_id": product_id, "status": "failed"})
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

    try:
        sync_log = PlatformSyncLog(
            product_id=product.id,
            platform_id=1,
            sync_status="success",
            last_sync_at=datetime.utcnow(),
            last_success_at=datetime.utcnow()
        )
        db.add(sync_log)
        db.commit()
    except Exception as e:
        print("LOG ERROR:", e)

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

        # ❌ Not found or not synced
        if not product or not product.shopify_product_id:
            failed.append({"id": pid, "reason": "Not synced or not found"})
            continue

        try:
            url = f"{SHOP_URL}/admin/api/{API_VERSION}/products/{product.shopify_product_id}.json"

            response = requests.delete(url, headers=get_headers())

            # 🔥 DEBUG LOG (VERY IMPORTANT)
            print(f"🗑️ Deleting Product ID {pid} → Shopify Response:", response.status_code, response.text)

            # ✅ FIX: Shopify can return 200 OR 204
            if response.status_code in [200, 204]:

                # ✅ ONLY REMOVE PLATFORM LINK (DO NOT DELETE DB PRODUCT)
                product.shopify_product_id = None
                db.commit()

                deleted.append(pid)

            else:
                failed.append({
                    "id": pid,
                    "error": response.text
                })

        except Exception as e:
            failed.append({
                "id": pid,
                "error": str(e)
            })

    return {
        "deleted": deleted,
        "failed": failed
    }


# =========================
# UPDATE BULK (🔥 FINAL FIXED)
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
            # UPDATE PRODUCT (NO IMAGE ❌)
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
            # GET LOCATION
            # =========================
            location_res = requests.get(
                f"{SHOP_URL}/admin/api/{API_VERSION}/locations.json",
                headers=get_headers()
            )

            location_id = location_res.json()["locations"][0]["id"]

            # =========================
            # 🔥 LOOP VARIANTS (FIXED)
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
                # UPDATE STOCK
                # =========================
                inv_res = requests.get(
                    f"{SHOP_URL}/admin/api/{API_VERSION}/variants/{variant.shopify_variant_id}.json",
                    headers=get_headers()
                )

                if inv_res.status_code == 200:
                    inventory_item_id = inv_res.json()["variant"]["inventory_item_id"]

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

                    requests.post(
                        f"{SHOP_URL}/admin/api/{API_VERSION}/inventory_levels/set.json",
                        headers=get_headers(),
                        json={
                            "location_id": location_id,
                            "inventory_item_id": inventory_item_id,
                            "available": variant.stock
                        }
                    )

                # =========================
                # 🔥 FIX VARIANT IMAGE ICON (FINAL)
                # =========================
                if variant.image:
                    image_src = variant.image

                    if "http" not in image_src:
                        image_src = f"http://127.0.0.1:8000/{image_src.lstrip('/')}"

                    img_list_res = requests.get(
                        f"{SHOP_URL}/admin/api/{API_VERSION}/products/{product.shopify_product_id}/images.json",
                        headers=get_headers()
                    )

                    existing_images = img_list_res.json().get("images", [])

                    image_id = None

                    # STEP 1: find matching image (by src contains)
                    for img in existing_images:
                        if variant.image.split("/")[-1] in img.get("src", ""):
                            image_id = img.get("id")

                            # ✅ ALWAYS LINK (IMPORTANT FIX)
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
                            break

                    # STEP 2: if not found → upload + link
                    if not image_id:
                        # STEP 1: Upload image
                        img_res = requests.post(
                            f"{SHOP_URL}/admin/api/{API_VERSION}/products/{product.shopify_product_id}/images.json",
                            headers=get_headers(),
                            json={
                                "image": {
                                    "src": image_src
                                }
                            }
                        )

                        if img_res.status_code in [200, 201]:
                            image_id = img_res.json()["image"]["id"]

                            # STEP 2: LINK image to variant (🔥 FIXED)
                            requests.put(
                                f"{SHOP_URL}/admin/api/{API_VERSION}/products/{product.shopify_product_id}/images/{image_id}.json",
                                headers=get_headers(),
                                json={
                                    "image": {
                                        "id": image_id,
                                        "variant_ids": [variant.shopify_variant_id]  # ✅ FIXED
                                    }
                                }
                            ) 

            # ✅ SUCCESS
            updated.append(pid)

        except Exception as e:
            failed.append({
                "id": pid,
                "error": str(e)
            })

    return {
        "updated": updated,
        "failed": failed
    }

@router.get("/get-location")
def get_location():
    url = f"{SHOP_URL}/admin/api/{API_VERSION}/locations.json"
    response = requests.get(url, headers=get_headers())
    return response.json()


@router.post("/webhook/orders")
async def shopify_order_webhook(
    data: ShopifyOrderWebhook,
    db: Session = Depends(get_db)
):
    try:
        print("🔥 WEBHOOK HIT")
        print("📦 Shopify Order Received:", data.dict())

        from app.models.order import Order
        from app.models.inventory_log import InventoryLog

        # ================= DUPLICATE CHECK (🔥 ADDED) =================
        shopify_order_id = str(data.id)

        existing_order = db.query(Order).filter(
            Order.platform == "shopify",
            Order.platform_order_id == shopify_order_id
        ).first()

        if existing_order:
            print("⚠️ Duplicate webhook ignored:", shopify_order_id)
            return {"status": "duplicate_ignored"}

        # ================= PAYMENT METHOD =================
        payment_method = "unknown"

        if data.gateway:
            payment_method = data.gateway
        elif data.payment_gateway_names:
            payment_method = ", ".join(data.payment_gateway_names)

        # ================= LOOP ITEMS =================
        for item in data.line_items:

            sku = str(item.sku).strip() if item.sku else None
            shopify_variant_id = str(item.variant_id).strip() if item.variant_id else None

            print("🔍 SKU FROM SHOPIFY:", sku)
            print("🔍 VARIANT ID FROM SHOPIFY:", shopify_variant_id)

            quantity = int(item.quantity or 1)

            # ================= FIND VARIANT =================
            variant = None

            if sku:
                variant = db.query(Variant).filter(
                    Variant.sku == sku
                ).first()

            if not variant and shopify_variant_id:
                variant = db.query(Variant).filter(
                    Variant.shopify_variant_id == str(item.variant_id)
                ).first()

            if not variant:
                print("❌ Variant NOT FOUND:", sku, shopify_variant_id)
                continue

            print("✅ Variant Found:", variant.id)

            # ================= STOCK =================
            old_stock = variant.stock or 0
            variant.stock = max(0, old_stock - quantity)

            # ================= SAFE VALUES =================
            product_name = variant.product.name if variant.product else "Unknown Product"
            variant_name = f"{variant.variant_name}: {variant.variant_value}" if variant.variant_name else "Default"

            price = float(variant.price or 0)
            total_price = price * quantity

            customer_name = data.customer.first_name if data.customer else "Guest"
            customer_email = data.email or "no-email"
            customer_phone = data.phone or "no-phone"

            # ================= CREATE ORDER =================
            new_order = Order(
                chat_id=0,
                product_id=variant.product_id,
                variant_id=variant.id,

                product_name=product_name,
                variant_name=variant_name,

                price=price,
                quantity=quantity,
                total_price=total_price,

                status="confirmed",

                platform="shopify",
                platform_order_id=shopify_order_id,

                payment_method=payment_method,
                payment_status=data.financial_status or "pending",

                customer_name=customer_name,
                customer_email=customer_email,
                customer_phone=customer_phone,
            )

            print("🧾 FINAL ORDER DATA:", new_order.__dict__)

            # ================= SAVE =================
            db.add(new_order)
            db.flush()
            db.refresh(new_order)

            print("✅ INSERTED ORDER ID:", new_order.id)

            # ================= INVENTORY LOG =================
            log = InventoryLog(
                product_id=variant.product_id,
                variant_id=variant.id,
                change_type="order",
                quantity_change=-quantity,
                old_stock=old_stock,
                new_stock=variant.stock,
                platform="shopify"
            )

            db.add(log)

            # ================= SYNC =================
            try:
                from app.services.sync_service import sync_stock_to_all_platforms
                sync_stock_to_all_platforms(variant)
            except Exception as e:
                print("⚠️ Sync error:", e)

        db.commit()

        print("✅ ORDER SAVED SUCCESSFULLY")
        return {"status": "success"}

    except Exception as e:
        db.rollback()
        import traceback
        traceback.print_exc()
        print("❌ WEBHOOK ERROR:", str(e))
        return {"status": "error"}


def update_shopify_product(product_id):
    try:
        print("🔄 Updating Shopify product:", product_id)

        # 🔥 TEMP SUCCESS MOCK
        print("✅ Shopify update simulated successfully")

        return {"status": "success"}

    except Exception as e:
        print("❌ Shopify update error:", str(e))
        return {"status": "error"}