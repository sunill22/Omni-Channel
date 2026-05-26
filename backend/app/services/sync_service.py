def sync_stock_to_all_platforms(variant):
    # ================= TELEGRAM UPDATE =================
    try:
        from app.routes.telegram_routes import update_to_telegram

        print("📡 Syncing to Telegram...")
        update_to_telegram(variant.product_id)

    except Exception as e:
        print("❌ Telegram sync failed:", e)

    # ================= SHOPIFY UPDATE =================
    try:
        from app.routes import shopify_routes

        print("🛒 Syncing to Shopify...")

        # ✅ Check if function exists before calling
        if hasattr(shopify_routes, "update_shopify_product"):
            shopify_routes.update_shopify_product(variant.product_id)
        else:
            print("⚠️ update_shopify_product function not found in shopify_routes")

    except Exception as e:
        print("❌ Shopify sync failed:", e)