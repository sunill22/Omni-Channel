from fastapi import APIRouter, Request, Query
import requests
import os
from app.utils.stripe_service import create_checkout_session

router = APIRouter()

VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "my_verify_token")
ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")

FACEBOOK_CATALOG_ID = os.getenv("FACEBOOK_CATALOG_ID")
FACEBOOK_ACCESS_TOKEN = os.getenv("FACEBOOK_ACCESS_TOKEN")

# =========================
# 🧠 TEMP MEMORY
# =========================
user_sessions = {}

PRODUCTS_PER_PAGE = 5


# =========================
# 📦 GET PRODUCTS
# =========================
def get_facebook_products():

    if not FACEBOOK_CATALOG_ID or not FACEBOOK_ACCESS_TOKEN:
        print("❌ Missing FB Catalog config")
        return []

    url = f"https://graph.facebook.com/v19.0/{FACEBOOK_CATALOG_ID}/products"

    params = {
        "access_token": FACEBOOK_ACCESS_TOKEN,
        "fields": "name,price,description,image_url"
    }

    res = requests.get(url, params=params)

    if res.status_code != 200:
        print("❌ FB API Error:", res.text)
        return []

    return res.json().get("data", [])


# =========================
# 📤 MENU (UPDATED)
# =========================
def send_menu(phone):

    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {
                "text": "👋 Welcome!\nChoose an option:"
            },
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": "products", "title": "🛍 Products"}},
                    {"type": "reply", "reply": {"id": "search", "title": "🔍 Search"}},
                    {"type": "reply", "reply": {"id": "help", "title": "❓ Help"}}
                ]
            }
        }
    }

    res = requests.post(url, headers=headers, json=payload)
    print("📤 MENU STATUS:", res.status_code)
    print("📤 MENU RESPONSE:", res.text)


# =========================
# 📤 PRODUCT LIST (PAGINATION)
# =========================
def send_product_list(phone, products, page=1):

    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    start = (page - 1) * PRODUCTS_PER_PAGE
    end = start + PRODUCTS_PER_PAGE

    sliced = products[start:end]

    rows = []

    for i, p in enumerate(sliced, start=start + 1):
        rows.append({
            "id": str(i),
            "title": p.get("name", "No Name"),
            "description": f"💰 {p.get('price', 'N/A')}"
        })

    # NEXT
    if end < len(products):
        rows.append({
            "id": "next_page",
            "title": "➡️ Next",
            "description": "More products"
        })

    # PREV
    if page > 1:
        rows.append({
            "id": "prev_page",
            "title": "⬅️ Previous",
            "description": "Go back"
        })

    # BACK
    rows.append({
        "id": "back_menu",
        "title": "🔙 Back to Menu",
        "description": "Main menu"
    })

    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "interactive",
        "interactive": {
            "type": "list",
            "body": {
                "text": f"🛍️ Products (Page {page})"
            },
            "action": {
                "button": "View Products",
                "sections": [
                    {
                        "title": "Products",
                        "rows": rows
                    }
                ]
            }
        }
    }

    requests.post(url, headers=headers, json=payload)

    user_sessions[phone] = {
        "products": products,
        "page": page
    }


# =========================
# 📤 IMAGE
# =========================
def send_product_image(phone, product):

    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    image_url = product.get("image_url")

    if not image_url:
        send_whatsapp_message(phone, "⚠️ Image not available")
        return

    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "image",
        "image": {
            "link": image_url,
            "caption": f"{product.get('name')}\n💰 {product.get('price')}"
        }
    }

    requests.post(url, headers=headers, json=payload)


# =========================
# 📤 BUY BUTTON
# =========================
def send_buy_button(phone, product):

    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {
                "text": f"🛍 {product.get('name')}\n💰 {product.get('price')}\n\nConfirm purchase?"
            },
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": "buy_now", "title": "✅ Buy Now"}},
                    {"type": "reply", "reply": {"id": "back_menu", "title": "🔙 Back"}}
                ]
            }
        }
    }

    requests.post(url, headers=headers, json=payload)


# =========================
# WEBHOOK VERIFY
# =========================
@router.get("/webhook")
def verify_webhook(
    request: Request,
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge")
):
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        return int(hub_challenge)
    return {"error": "Verification failed"}


# =========================
# RECEIVE MESSAGE
# =========================
@router.post("/webhook")
async def receive_message(request: Request):
    data = await request.json()

    try:
        value = data["entry"][0]["changes"][0]["value"]

        if "statuses" in value:
            return {"status": "ok"}

        msg = value["messages"][0]
        phone = msg["from"]

        # TEXT / INTERACTIVE
        if msg.get("type") == "interactive":
            interactive = msg["interactive"]
            if interactive["type"] == "button_reply":
                text = interactive["button_reply"]["id"]
            else:
                text = interactive["list_reply"]["id"]
        else:
            text = msg.get("text", {}).get("body", "").lower().strip()

        print("💬", text)

        # MENU
        if text in ["hi", "hello", "start"]:
            send_menu(phone)
            return {"status": "ok"}

        # PRODUCTS
        if text == "products":
            products = get_facebook_products()
            send_product_list(phone, products, 1)
            return {"status": "ok"}

        # SEARCH
        elif text == "search":
            user_sessions[phone] = {"search_mode": True}
            send_whatsapp_message(phone, "🔍 Send product name")
            return {"status": "ok"}

        # SEARCH RESULT
        elif user_sessions.get(phone, {}).get("search_mode"):
            keyword = text
            products = get_facebook_products()
            filtered = [p for p in products if keyword in p.get("name", "").lower()]
            send_product_list(phone, filtered, 1)
            return {"status": "ok"}

        # NEXT
        elif text == "next_page":
            session = user_sessions.get(phone)
            send_product_list(phone, session["products"], session["page"] + 1)
            return {"status": "ok"}

        # PREV
        elif text == "prev_page":
            session = user_sessions.get(phone)
            send_product_list(phone, session["products"], max(1, session["page"] - 1))
            return {"status": "ok"}

        # SELECT PRODUCT
        elif text.isdigit():
            session = user_sessions.get(phone)
            products = session["products"]

            selected = products[int(text) - 1]
            user_sessions[phone] = selected

            send_product_image(phone, selected)
            send_buy_button(phone, selected)

            return {"status": "ok"}

        # BUY
        elif text == "buy_now":

            product = user_sessions.get(phone)

            if not product:
                send_whatsapp_message(phone, "⚠️ No product selected")
                return {"status": "ok"}

            # 🔥 CREATE STRIPE PAYMENT LINK
            payment_url = create_checkout_session(product)

            # 🔥 SEND PAYMENT LINK TO USER
            send_whatsapp_message(
                phone,
                f"💳 Complete your payment here:\n{payment_url}"
            )

            return {"status": "ok"}

        elif text == "help":
            send_whatsapp_message(phone, "Type 'products' or use menu")

        else:
            send_menu(phone)

    except Exception as e:
        print("❌ ERROR:", e)

    return {"status": "ok"}


# =========================
# SEND TEXT
# =========================
def send_whatsapp_message(to, message):

    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": message}
    }

    requests.post(url, headers=headers, json=payload)
     