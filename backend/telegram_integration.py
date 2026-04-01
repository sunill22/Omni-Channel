import requests
import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")

# 🔥 VALIDATIONS
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN not set")

if not CHANNEL_ID:
    raise ValueError("TELEGRAM_CHANNEL_ID not set")

TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"


# =====================================
# 📩 SEND TEXT TO CHANNEL
# =====================================
def send_message_to_channel(text: str):
    try:
        print("📤 Sending TEXT to Telegram channel...")

        url = f"{TELEGRAM_API}/sendMessage"
        payload = {
            "chat_id": CHANNEL_ID,
            "text": text,
            "parse_mode": "HTML"
        }

        response = requests.post(url, json=payload, timeout=10)

        print("📡 Telegram TEXT response:", response.text)

        data = response.json()

        # ✅ RETURN message_id (FIX ADDED)
        if response.status_code == 200 and "result" in data:
            return data["result"]["message_id"]

        if response.status_code != 200:
            print("❌ Telegram TEXT error:", response.text)

        return None

    except Exception as e:
        print("❌ Telegram TEXT exception:", str(e))
        return None


# =====================================
# 🖼️ SEND PRODUCT IMAGE TO CHANNEL
# =====================================
def send_product_to_channel(image_url: str, caption: str):
    try:
        print("🔥 Sending PRODUCT to Telegram channel...")
        print("🖼️ Image URL:", image_url)
        print("📝 Caption:", caption)

        url = f"{TELEGRAM_API}/sendPhoto"

        # ✅ ADD BUY BUTTON HERE
        payload = {
            "chat_id": CHANNEL_ID,
            "photo": image_url,
            "caption": caption,
            "parse_mode": "HTML",
            "reply_markup": {
                "inline_keyboard": [
                    [
                        {
                            "text": "🛒 Buy Now",
                            "url": "https://t.me/@ShreSunBot"
                        }
                    ]
                ]
            }
        }

        response = requests.post(url, json=payload, timeout=10)

        print("📡 Telegram PHOTO response:", response.text)

        data = response.json()

        # ✅ RETURN message_id (IMPORTANT)
        if response.status_code == 200 and "result" in data:
            return data["result"]["message_id"]

        # 🔥 FALLBACK
        if response.status_code != 200:
            print("⚠️ Image failed, sending as text instead...")
            send_message_to_channel(caption)

        return None

    except Exception as e:
        print("❌ Telegram PHOTO exception:", str(e))
        return None


# =====================================
# ❌ DELETE MESSAGE FROM CHANNEL
# =====================================
def delete_message_from_channel(message_id: int):
    try:
        print(f"🗑️ Deleting message {message_id} from Telegram channel...")

        url = f"{TELEGRAM_API}/deleteMessage"

        payload = {
            "chat_id": CHANNEL_ID,
            "message_id": message_id
        }

        response = requests.post(url, json=payload, timeout=10)

        print("📡 Delete response:", response.text)

        if response.status_code != 200:
            print("❌ Delete error:", response.text)
            return False

        return True

    except Exception as e:
        print("❌ Delete exception:", str(e))
        return False