from fastapi import APIRouter, Request, HTTPException
import stripe
import os

from app.utils.stripe_service import create_checkout_session

router = APIRouter()

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
endpoint_secret = os.getenv("STRIPE_WEBHOOK_SECRET")


# =========================
# ✅ TEST ROUTE (OPEN IN BROWSER)
# =========================
@router.get("/test-payment")
def test_payment():

    # 🔥 Dummy product (for testing)
    product = {
        "name": "Test Product",
        "price": 100
    }

    checkout_url = create_checkout_session(product)

    if not checkout_url:
        raise HTTPException(status_code=500, detail="Stripe session failed")

    return {
        "checkout_url": checkout_url
    }


# =========================
# ✅ WEBHOOK
# =========================
@router.post("/webhook")
async def stripe_webhook(request: Request):

    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )

    except Exception as e:
        print("❌ Webhook Error:", str(e))
        return {"error": str(e)}

    print("🔥 EVENT RECEIVED:", event["type"])

    # =========================
    # ✅ PAYMENT SUCCESS
    # =========================
    if event["type"] == "checkout.session.completed":

        session = event["data"]["object"]

        print("✅ PAYMENT SUCCESS")
        print("💰 Amount:", session.get("amount_total"))
        print("📦 Product:", session.get("metadata"))

        # 👉 FUTURE:
        # save order
        # reduce stock
        # send WhatsApp

    # =========================
    # ❌ PAYMENT FAILED / CANCEL
    # =========================
    elif event["type"] == "checkout.session.expired":

        session = event["data"]["object"]
        print("❌ PAYMENT EXPIRED:", session.get("id"))

    return {"status": "success"}


# =========================
# ✅ SUCCESS PAGE (TEST)
# =========================
@router.get("/success")
def payment_success():
    return {"message": "✅ Payment Successful"}


# =========================
# ❌ CANCEL PAGE (TEST)
# =========================
@router.get("/cancel")
def payment_cancel():
    return {"message": "❌ Payment Cancelled"}