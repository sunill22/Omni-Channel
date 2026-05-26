from fastapi import APIRouter, Request, Body, HTTPException, Depends
import requests
import os
from app.database.db import SessionLocal, get_db
from app.models.product import Product
from app.models.variant import Variant
from telegram_integration import send_product_to_channel, send_message_to_channel, delete_message_from_channel
from app.models.telegram_sync_logs import TelegramSyncLogs
from sqlalchemy.sql import func
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from shopify_integration import set_inventory

router = APIRouter()

class BulkDeleteRequest(BaseModel):
    product_ids: List[int]


BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set")

TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"


# =====================================
# 🚀 PUSH TO TELEGRAM (UPDATED WITH VARIANTS + BUTTON)
# =====================================
@router.post("/push-to-telegram")
def push_to_telegram(product_ids: list[int] = Body(...)):
    db = SessionLocal()

    pushed = []
    not_found = []

    for pid in product_ids:
        product = db.query(Product).filter(Product.id == pid).first()

        if not product:
            not_found.append(pid)
            continue

        # ✅ VARIANT DETAILS
        variant_text = ""
        variants = db.query(Variant).filter(Variant.product_id == product.id).all()

        if variants:
            variant_text += "\n\n🔽 <b>Variants:</b>\n"
            for v in variants:
                variant_text += (
                    f"\n🔹 {v.variant_name}: {v.variant_value}"
                    f"\n💰 ₹{v.price}"
                    f"\n📦 Stock: {v.stock}\n"
                )

        # ✅ FINAL CAPTION
        caption = (
            f"📦 <b>{product.name}</b>\n"
            f"📝 {product.description or 'No description'}\n"
            f"💰 Base Price: ₹{product.price}\n"
            f"📦 Stock: {product.stock}"
            f"{variant_text}"
        )

        # ✅ BUY NOW BUTTON
        BOT_USERNAME = "ShreSunBot"  # 🔥 FIX THIS

        reply_markup = {
            "inline_keyboard": [
                [
                    {
                        "text": "Buy Now",
                        "url": f"https://t.me/ShreSunBot?start=buy_{product.id}"
                    }
                ]
            ]
        }

        # ✅ SEND WITH BUTTON
        url = f"{TELEGRAM_API}/sendPhoto"
        payload = {
            "chat_id": os.getenv("TELEGRAM_CHANNEL_ID"),
            "photo": product.image_url,
            "caption": caption,
            "parse_mode": "HTML",
            "reply_markup": reply_markup
        }

        response = requests.post(url, json=payload)

        data = response.json()

        print("TELEGRAM RESPONSE:", data)

        # ================= SAVE TO DB =================
        if data.get("ok"):

            message_id = data["result"]["message_id"]
            chat_id = data["result"]["chat"]["id"]

            log = TelegramSyncLogs(
                product_id=product.id,
                variant_id=None,  # or variant.id if available
                chat_id=chat_id,
                message_id=message_id,
                action="PUSH",
                sync_status="SUCCESS",
                request_payload=payload,
                response_payload=data
            )

            db.add(log)
            db.commit()

        else:
            log = TelegramSyncLogs(
                product_id=product.id,
                action="PUSH",
                sync_status="FAILED",
                error_message=str(data)
            )

            db.add(log)
            db.commit()

        msg_id = None
        if response.status_code == 200 and "result" in data:
            msg_id = data["result"]["message_id"]

        if msg_id:
            product.telegram_message_id = msg_id
            db.commit()

        pushed.append(pid)

    db.close()

    return {
        "message": "Push completed 🚀",
        "pushed_products": pushed,
        "not_found": not_found
    }

# =====================================
# 🤖 TELEGRAM WEBHOOK (UNCHANGED except BUY FLOW)
# =====================================
@router.post("/webhook")
async def telegram_webhook(request: Request):
    try:
        data = await request.json()
        db = SessionLocal()

        if "callback_query" in data:
            query = data["callback_query"]
            chat_id = query["message"]["chat"]["id"]
            data_value = query["data"]

            if data_value == "products":
                products = db.query(Product).all()
                if not products:
                    send_message(chat_id, "No products found ❌")
                else:
                    send_product_list(chat_id, products)

            elif data_value == "sync":
                send_message(chat_id, "Sync started... ⏳")

            elif data_value == "help":
                send_message(chat_id, "Use buttons to navigate")

            elif data_value == "back_to_products":
                products = db.query(Product).all()
                send_product_list(chat_id, products, show_menu_button=False)

            elif data_value.startswith("product_"):
                product_id = int(data_value.split("_")[1])
                product = db.query(Product).filter(Product.id == product_id).first()

                if product:
                    caption = (
                        f"📦 {product.name}\n"
                        f"📝 {product.description or 'No description'}\n"
                        f"📦 Stock: {product.stock or 'N/A'}\n"
                        f"⏳ ETA: {getattr(product, 'eta', 'N/A')}"
                    )
                    send_product_detail_image(chat_id, product.image_url, caption, product.id)
                else:
                    send_message(chat_id, "Product not found ❌")

            elif data_value.startswith("variants_"):
                product_id = int(data_value.split("_")[1])
                variants = db.query(Variant).filter(Variant.product_id == product_id).all()

                if not variants:
                    send_message(chat_id, "No variants found ❌")
                else:
                    for v in variants:
                        caption = (
                            f"📦 {v.variant_name}: {v.variant_value}\n"
                            f"💰 ₹{v.price}\n"
                            f"📝 {v.description or 'No description'}\n"
                            f"📦 Stock: {v.stock or 'N/A'}"
                        )
                        send_variant(chat_id, v, caption, product_id)

            # =====================================
            # 🔥 UPDATED BUY FLOW (STRIPE INTEGRATION)
            # =====================================
            elif data_value.startswith("buy_"):
                variant_id = int(data_value.split("_")[1])
                variant = db.query(Variant).filter(Variant.id == variant_id).first()

                if variant:

                    if variant.stock <= 0:
                        send_message(chat_id, "❌ Out of stock")
                        return

                    # ✅ IMPORT STRIPE SERVICE
                    from app.utils.stripe_service import create_checkout_session

                    product_data = {
                        "name": f"{variant.product.name} ({variant.variant_value})",
                        "price": variant.price
                    }

                    checkout_url = create_checkout_session(product_data)

                    if not checkout_url:
                        send_message(chat_id, "❌ Payment initialization failed")
                        return

                    # ✅ SEND PAYMENT BUTTON
                    keyboard = [
                        [{
                            "text": "💳 Pay Now",
                            "url": checkout_url
                        }],
                        [{
                            "text": "🔙 Back to Variants",
                            "callback_data": f"variants_{variant.product_id}"
                        }]
                    ]

                    payload = {
                        "chat_id": chat_id,
                        "text": f"🛍 {variant.product.name}\n💰 ₹{variant.price}\n\nClick below to pay:",
                        "reply_markup": {"inline_keyboard": keyboard}
                    }

                    requests.post(f"{TELEGRAM_API}/sendMessage", json=payload)

                else:
                    send_message(chat_id, "Variant not found ❌")

            db.close()
            return {"ok": True}

        if "message" in data:
            print("MESSAGE RECEIVED:", data)
            
            chat_id = data["message"]["chat"]["id"]
            text = data["message"].get("text", "").strip()

            if text.startswith("/start"):
                send_buttons(chat_id)

            elif text == "/help" or text == "ℹ️ Help":
                send_message(chat_id, "Use buttons to navigate")

            elif text == "/products":
                products = db.query(Product).all()
                send_product_list(chat_id, products)

            elif text == "/sync":
                send_message(chat_id, "Sync started... ⏳")

            elif text == "/orders":
                from app.models.order import Order

                orders = db.query(Order).filter(Order.chat_id == chat_id).all()

                if not orders:
                    send_message(chat_id, "You have no orders ❌")
                else:
                    msg = "🛒 Your Orders:\n\n"
                    for o in orders:
                        msg += f"📦 {o.product_name}\n"
                        msg += f"🔹 {o.variant_name}\n"
                        msg += f"💰 ₹{o.price}\n"
                        msg += f"📊 Status: {o.status}\n\n"

                    send_message(chat_id, msg)

            else:
                send_message(chat_id, f"You said: {text}")

            db.close()

        return {"ok": True}

    except Exception as e:
        print("Telegram webhook error:", str(e))
        return {"ok": False}


# =====================================
# 📩 SEND TEXT MESSAGE
# =====================================
def send_message(chat_id: int, text: str, buttons=None):
    payload = {"chat_id": chat_id, "text": text}
    if buttons:
        payload["reply_markup"] = {"inline_keyboard": [[btn] for btn in buttons]}
    requests.post(f"{TELEGRAM_API}/sendMessage", json=payload)


# =====================================
# 🔘 MAIN MENU BUTTONS
# =====================================
def send_buttons(chat_id):
    buttons = [
        {"text": "🛍️ Products", "callback_data": "products"},
        {"text": "🔄 Sync", "callback_data": "sync"},
        {"text": "ℹ️ Help", "callback_data": "help"},
    ]
    send_message(chat_id, "Choose an option:", buttons=buttons)


# =====================================
# 📝 PRODUCT LIST
# =====================================
def send_product_list(chat_id, products, show_menu_button=True):
    keyboard = []

    for p in products:
        keyboard.append([{"text": p.name, "callback_data": f"product_{p.id}"}])

    if show_menu_button:
        keyboard.append([{"text": "🔄 Back to Menu", "callback_data": "back_to_products"}])

    payload = {
        "chat_id": chat_id,
        "text": "🛍️ Products list:",
        "reply_markup": {"inline_keyboard": keyboard},
    }

    requests.post(f"{TELEGRAM_API}/sendMessage", json=payload)


# =====================================
# 🖼️ PRODUCT DETAIL
# =====================================
def send_product_detail_image(chat_id, image_url, caption, product_id):
    keyboard = [
        [{"text": "📦 Variants", "callback_data": f"variants_{product_id}"}],
        [{"text": "🔙 Back to Products", "callback_data": "back_to_products"}],
    ]

    payload = {
        "chat_id": chat_id,
        "photo": image_url,
        "caption": caption,
        "reply_markup": {"inline_keyboard": keyboard},
    }

    requests.post(f"{TELEGRAM_API}/sendPhoto", json=payload)


# =====================================
# 🛒 VARIANTS
# =====================================
def send_variant(chat_id, variant, caption, product_id):
    keyboard = [
        [{"text": "🛒 Buy", "callback_data": f"buy_{variant.id}"}],
        [{"text": "ℹ️ Details", "callback_data": f"details_{variant.id}"}],
        [{"text": "🔙 Back to Product", "callback_data": f"product_{product_id}"}],
    ]

    payload = {
        "chat_id": chat_id,
        "photo": variant.image,
        "caption": caption,
        "reply_markup": {"inline_keyboard": keyboard},
    }

    requests.post(f"{TELEGRAM_API}/sendPhoto", json=payload)

# =====================================
# 🔄 AUTO UPDATE TELEGRAM MESSAGE AFTER STOCK CHANGE
# =====================================
def update_telegram_message(product_id: int):
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()

        if not product:
            return

        # ❌ DELETE OLD MESSAGE
        if product.telegram_message_id:
            try:
                delete_message_from_channel(product.telegram_message_id)
            except:
                pass

        # ✅ REBUILD VARIANT TEXT
        variant_text = ""
        variants = db.query(Variant).filter(Variant.product_id == product.id).all()

        if variants:
            variant_text += "\n\n🔽 <b>Variants:</b>\n"
            for v in variants:
                variant_text += (
                    f"\n🔹 {v.variant_name}: {v.variant_value}"
                    f"\n💰 ₹{v.price}"
                    f"\n📦 Stock: {v.stock}\n"
                )

        # ✅ NEW CAPTION WITH UPDATED STOCK
        caption = (
            f"🔄 <b>Stock Updated</b>\n\n"
            f"📦 {product.name}\n"
            f"📝 {product.description or 'No description'}\n"
            f"💰 ₹{product.price}\n"
            f"📦 Stock: {product.stock}"
            f"{variant_text}"
        )

        # ✅ SEND NEW MESSAGE
        msg_id = send_product_to_channel(product.image_url, caption)

        if msg_id:
            product.telegram_message_id = msg_id
            db.commit()

    except Exception as e:
        print("Telegram update error:", str(e))
    finally:
        db.close()

# =====================================
# ❌ DELETE FROM TELEGRAM
# =====================================
@router.delete("/delete-from-telegram/{product_id}")
def delete_from_telegram(product_id: int):
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()

        if not product:
            return {"error": "Product not found"}

        # ================= GET FROM LOG TABLE =================
        logs = db.query(TelegramSyncLogs).filter(
            TelegramSyncLogs.product_id == product_id,
            TelegramSyncLogs.sync_status == "SUCCESS"
        ).all()

        if not logs:
            return {"error": "No Telegram messages found in logs"}

        deleted = []
        failed = []

        BOT_TOKEN = "YOUR_BOT_TOKEN"
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/deleteMessage"

        for log in logs:

            payload = {
                "chat_id": log.chat_id,
                "message_id": log.message_id
            }

            response = requests.post(url, json=payload)
            data = response.json()

            if data.get("ok"):
                log.action = "DELETE"
                log.sync_status = "SUCCESS"
                log.last_sync_at = func.now()
                deleted.append(log.message_id)
            else:
                log.sync_status = "FAILED"
                log.error_message = str(data)
                failed.append(log.message_id)

        # ================= OLD LOGIC (KEEP) =================
        if getattr(product, "telegram_message_id", None):
            try:
                delete_message_from_channel(product.telegram_message_id)
                product.telegram_message_id = None
            except:
                pass

        db.commit()

        return {
            "message": "Delete process completed",
            "deleted": deleted,
            "failed": failed
        }

    except Exception as e:
        db.rollback()
        return {"error": str(e)}

    finally:
        db.close()


# =====================================
# 🔄 UPDATE TO TELEGRAM (WITH VARIANTS)
# =====================================
@router.put("/update-to-telegram/{product_id}")
def update_to_telegram(product_id: int):
    db = SessionLocal()

    try:
        product = db.query(Product).filter(Product.id == product_id).first()

        if not product:
            return {"error": "Product not found"}

        if getattr(product, "telegram_message_id", None):
            delete_message_from_channel(product.telegram_message_id)

        # ✅ VARIANT DETAILS
        variant_text = ""
        variants = db.query(Variant).filter(Variant.product_id == product.id).all()

        if variants:
            variant_text += "\n\n🔽 <b>Variants:</b>\n"
            for v in variants:
                variant_text += (
                    f"\n🔹 {v.variant_name}: {v.variant_value}"
                    f"\n💰 ₹{v.price}"
                    f"\n📦 Stock: {v.stock}\n"
                )

        caption = (
            f"🔄 <b>Product Updated</b>\n\n"
            f"📦 {product.name}\n"
            f"📝 {product.description or 'No description'}\n"
            f"💰 ₹{product.price}\n"
            f"📦 Stock: {product.stock}"
            f"{variant_text}"
        )

        msg_id = send_product_to_channel(product.image_url, caption)

        if msg_id:
            product.telegram_message_id = msg_id
            db.commit()

        return {"message": "Product updated in Telegram successfully"}

    except Exception as e:
        db.rollback()
        return {"error": str(e)}

    finally:
        db.close()

# =====================================
# ❌ BULK DELETE FROM TELEGRAM ONLY (SAFE)
# =====================================
@router.post("/bulk-delete")
def bulk_delete_from_telegram(payload: BulkDeleteRequest, db: Session = Depends(get_db)):

    deleted = []
    failed = []

    for pid in payload.product_ids:
        product = db.query(Product).filter(Product.id == pid).first()

        if not product:
            failed.append({"id": pid, "reason": "Not found"})
            continue

        if not product.telegram_message_id:
            failed.append({"id": pid, "reason": "No message_id"})
            continue

        try:
            delete_message_from_channel(product.telegram_message_id)

            product.telegram_message_id = None
            db.commit()

            deleted.append(pid)

        except Exception as e:
            failed.append({"id": pid, "reason": str(e)})

    return {
        "deleted": deleted,
        "failed": failed
    }