from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.schemas.shopify import ShopifyOrderWebhook
router = APIRouter()

@router.post("/webhooks/orders/create")
async def shopify_order_webhook(request: Request):
    data = await request.json()

    print("✅ Webhook received")
    print(data)

    return {"status": "ok"}


@router.post("/webhooks/orders/update")
async def shopify_order_update_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    try:
        print("🔄 ORDER UPDATE WEBHOOK HIT")

        data = await request.json()
        print("📦 Updated Order:", data)

        from app.models.order import Order
        from app.models.variant import Variant
        from app.models.inventory_log import InventoryLog

        shopify_order_id = str(data.get("id"))

        # ================= FIND ORDER =================
        existing_orders = db.query(Order).filter(
            Order.platform == "shopify",
            Order.platform_order_id == shopify_order_id
        ).all()

        if not existing_orders:
            print("❌ Order not found for update:", shopify_order_id)
            return {"status": "order_not_found"}

        # ================= STATUS LOGIC =================
        new_status = "confirmed"

        if data.get("cancelled_at"):
            new_status = "cancelled"
        elif data.get("financial_status") == "refunded":
            new_status = "refunded"
        elif data.get("financial_status") == "paid":
            new_status = "paid"

        print("📌 Incoming Status:", new_status)

        # ================= UPDATE =================
        for order in existing_orders:

            old_status = order.status
            print(f"🔁 Old Status: {old_status} → New Status: {new_status}")

            # 🚫 RULE 1: NEVER change if already cancelled
            if old_status == "cancelled":
                print("⚠️ Order already cancelled, skipping update")
                continue

            # 🚫 RULE 2: Don't downgrade status
            priority = {
                "confirmed": 1,
                "paid": 2,
                "refunded": 3,
                "cancelled": 4
            }

            if priority.get(new_status, 0) < priority.get(old_status, 0):
                print("⚠️ Status downgrade blocked")
                continue

            # ================= APPLY STATUS =================
            order.status = new_status

            # ================= STOCK RESTORE =================
            if new_status == "cancelled":

                variant = db.query(Variant).filter(
                    Variant.id == order.variant_id
                ).first()

                if variant:
                    old_stock = variant.stock
                    variant.stock += order.quantity

                    print(f"🔁 Restored stock: {old_stock} → {variant.stock}")

                    log = InventoryLog(
                        product_id=variant.product_id,
                        variant_id=variant.id,
                        change_type="cancel",
                        quantity_change=order.quantity,
                        old_stock=old_stock,
                        new_stock=variant.stock,
                        platform="shopify"
                    )
                    db.add(log)

        db.commit()

        print("✅ ORDER UPDATED SUCCESSFULLY")
        return {"status": "updated"}

    except Exception as e:
        db.rollback()
        import traceback
        traceback.print_exc()
        print("❌ UPDATE WEBHOOK ERROR:", str(e))
        return {"status": "error"}