import stripe
import os

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")


def create_checkout_session(product):

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            mode="payment",

            # ✅ IMPORTANT: add metadata (used in webhook)
            metadata={
                "product_name": product.get("name"),
                "product_price": str(product.get("price"))
            },

            line_items=[
                {
                    "price_data": {
                        "currency": "inr",
                        "product_data": {
                            "name": product.get("name"),
                        },
                        "unit_amount": int(float(product.get("price")) * 100),
                    },
                    "quantity": 1,
                }
            ],

            # ✅ USE NGROK URL HERE
            success_url="https://enzo-distanceless-audry.ngrok-free.dev/success",
            cancel_url="https://enzo-distanceless-audry.ngrok-free.dev/cancel",
        )

        return session.url

    except Exception as e:
        print("❌ Stripe session error:", str(e))
        return None