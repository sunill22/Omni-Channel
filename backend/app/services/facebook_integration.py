import requests
import os
import time

FACEBOOK_TOKEN = os.getenv("FACEBOOK_ACCESS_TOKEN")
CATALOG_ID = os.getenv("FACEBOOK_CATALOG_ID")

# =========================
# YOUR FRONTEND/BACKEND BASE URL
# =========================
BASE_URL = "https://phosphorous-alvera-bounteously.ngrok-free.dev"

# =========================
# FACEBOOK GRAPH URL
# =========================
FACEBOOK_GRAPH_URL = f"https://graph.facebook.com/v25.0/{CATALOG_ID}/items_batch"


# =========================
# IMAGE URL FIX
# =========================
def get_image_url(raw_image):

    if not raw_image:
        return None

    return (
        raw_image
        if raw_image.startswith("http")
        else f"{BASE_URL}/{raw_image.lstrip('/')}"
    )


# =========================
# CACHE BUSTER
# =========================
def add_cache_buster(url):

    if not url:
        return url

    return f"{url}?t={int(time.time())}"


# =========================
# VARIANT IMAGE
# =========================
def get_variant_image(variant, fallback):

    if variant.image:
        return add_cache_buster(
            get_image_url(variant.image)
        )

    return add_cache_buster(fallback)


# =========================
# BUILD ITEM
# =========================
def build_item(product, variant, method):

    product_image = get_image_url(
        product.image_url
    )

    variant_image = get_variant_image(
        variant,
        product_image
    )

    # fallback image
    if not variant_image:
        variant_image = "https://via.placeholder.com/500"

    try:
        price_value = float(variant.price)
    except:
        price_value = 0.0

    # ✅ IMPORTANT
    retailer_id = f"{product.id}_{variant.sku}"

    # ✅ MAIN GROUP ID
    group_id = (
        product.sku
        if getattr(product, "sku", None)
        else f"GROUP_{product.id}"
    )

    item = {
        "method": method,
        "retailer_id": retailer_id,
        "data": {
            "id": retailer_id,

            # ✅ PRODUCT TITLE
            "title": product.name,

            # ✅ DESCRIPTION
            "description": product.description or "",

            # ✅ STOCK
            "availability": (
                "in stock"
                if variant.stock > 0
                else "out of stock"
            ),

            # ✅ CONDITION
            "condition": "new",

            # ✅ PRICE
            "price": f"{price_value:.2f} INR",

            # ✅ PRODUCT LINK
            "link": f"{BASE_URL}/product/{product.id}",

            # ✅ BRAND
            "brand": product.brand or "MyBrand",

            # ✅ IMAGE
            "image_link": variant_image,

            # ✅ VERY IMPORTANT FOR VARIANT DROPDOWN
            "item_group_id": group_id,

            # ✅ VARIANT TITLE
            "variant": (
                f"{variant.variant_name}: {variant.variant_value}"
                if variant.variant_name and variant.variant_value
                else "Default"
            ),

            # ✅ SELLER ITEM GROUP ID
            "seller_item_group_id": group_id,
        }
    }

    # =========================
    # VARIANT ATTRIBUTES
    # =========================
    if (
        variant.variant_name
        and
        variant.variant_value
    ):

        attr = variant.variant_name.lower()

        if attr == "color":
            item["data"]["color"] = (
                variant.variant_value
            )

        elif attr == "size":
            item["data"]["size"] = (
                variant.variant_value
            )

        elif attr == "storage":
            item["data"]["storage_capacity"] = (
                variant.variant_value
            )

        elif attr == "ram":
            item["data"]["memory"] = (
                variant.variant_value
            )

        else:
            item["data"][
                "additional_variant_attribute"
            ] = f"{attr}:{variant.variant_value}"

    return item


# =========================
# PUSH PRODUCT
# =========================
def push_product_to_facebook(
    product,
    variants
):

    if not variants:
        return {
            "status": "error",
            "message": "No variants found"
        }

    requests_data = []

    # =========================
    # ✅ CREATE PARENT ITEM
    # =========================
    parent_group_id = (
        product.sku
        if getattr(product, "sku", None)
        else f"GROUP_{product.id}"
    )

    parent_item = {
        "method": "CREATE",
        "retailer_id": parent_group_id,
        "data": {
            "id": parent_group_id,
            "title": product.name,
            "description": product.description or "",
            "availability": "in stock",
            "condition": "new",
            "price": "0.00 INR",
            "link": f"{BASE_URL}/product/{product.id}",
            "brand": product.brand or "MyBrand",
            "image_link": add_cache_buster(
                get_image_url(product.image_url)
            ),
            "item_group_id": parent_group_id
        }
    }

    requests_data.append(parent_item)

    # =========================
    # ✅ CREATE VARIANTS
    # =========================
    for variant in variants:

        requests_data.append(
            build_item(
                product,
                variant,
                "CREATE"
            )
        )

    payload = {
        "item_type": "PRODUCT_ITEM",
        "requests": requests_data
    }

    print("FACEBOOK PUSH PAYLOAD:", payload)

    response = requests.post(
        FACEBOOK_GRAPH_URL,
        params={
            "access_token": FACEBOOK_TOKEN
        },
        json=payload
    )

    print(
        "PUSH RESPONSE:",
        response.status_code,
        response.text
    )

    return response.json()


# =========================
# UPDATE PRODUCT
# =========================
def update_product_on_facebook(
    product,
    variants
):

    requests_data = []

    # =========================
    # ✅ UPDATE PARENT
    # =========================
    parent_group_id = (
        product.sku
        if getattr(product, "sku", None)
        else f"GROUP_{product.id}"
    )

    parent_item = {
        "method": "UPDATE",
        "retailer_id": parent_group_id,
        "data": {
            "id": parent_group_id,
            "title": product.name,
            "description": product.description or "",
            "availability": "in stock",
            "condition": "new",
            "price": "0.00 INR",
            "link": f"{BASE_URL}/product/{product.id}",
            "brand": product.brand or "MyBrand",
            "image_link": add_cache_buster(
                get_image_url(product.image_url)
            ),
            "item_group_id": parent_group_id
        }
    }

    requests_data.append(parent_item)

    # =========================
    # UPDATE VARIANTS
    # =========================
    for variant in variants:

        requests_data.append(
            build_item(
                product,
                variant,
                "UPDATE"
            )
        )

    payload = {
        "item_type": "PRODUCT_ITEM",
        "allow_upsert": True,
        "requests": requests_data
    }

    print("FACEBOOK UPDATE PAYLOAD:", payload)

    response = requests.post(
        FACEBOOK_GRAPH_URL,
        params={
            "access_token": FACEBOOK_TOKEN
        },
        json=payload
    )

    print(
        "UPDATE RESPONSE:",
        response.status_code,
        response.text
    )

    return response.json()


# =========================
# DELETE
# =========================
def delete_product_from_facebook(product, variants):

    url = f"https://graph.facebook.com/v25.0/{CATALOG_ID}/items_batch"

    headers = {
        "Authorization": f"Bearer {FACEBOOK_TOKEN}",
        "Content-Type": "application/json"
    }

    results = []

    # ✅ DELETE VARIANTS
    for variant in variants:

        retailer_id = f"{product.id}_{variant.sku}"

        payload = {
            "item_type": "PRODUCT_ITEM",
            "requests": [
                {
                    "method": "DELETE",
                    "data": {
                        "id": retailer_id
                    }
                }
            ]
        }

        print("DELETE PAYLOAD:", payload)

        response = requests.post(
            url,
            headers=headers,
            json=payload
        )

        print("DELETE RESPONSE:", response.status_code, response.text)

        try:
            response_data = response.json()
        except:
            response_data = response.text

        results.append({
            "id": retailer_id,
            "status": response.status_code,
            "response": response_data
        })

    # =========================
    # ✅ DELETE PARENT
    # =========================
    parent_group_id = (
        product.sku
        if getattr(product, "sku", None)
        else f"GROUP_{product.id}"
    )

    parent_payload = {
        "item_type": "PRODUCT_ITEM",
        "requests": [
            {
                "method": "DELETE",
                "data": {
                    "id": parent_group_id
                }
            }
        ]
    }

    response = requests.post(
        url,
        headers=headers,
        json=parent_payload
    )

    print("PARENT DELETE RESPONSE:", response.status_code, response.text)

    return results


# =========================
# BULK PUSH
# =========================
def push_bulk_products_to_facebook(
    products_with_variants
):

    requests_data = []

    used_ids = set()

    for product, variants in products_with_variants:

        parent_group_id = (
            product.sku
            if getattr(product, "sku", None)
            else f"GROUP_{product.id}"
        )

        # ✅ PARENT
        if parent_group_id not in used_ids:

            used_ids.add(parent_group_id)

            requests_data.append({
                "method": "CREATE",
                "retailer_id": parent_group_id,
                "data": {
                    "id": parent_group_id,
                    "title": product.name,
                    "description": product.description or "",
                    "availability": "in stock",
                    "condition": "new",
                    "price": "0.00 INR",
                    "link": f"{BASE_URL}/product/{product.id}",
                    "brand": product.brand or "MyBrand",
                    "image_link": add_cache_buster(
                        get_image_url(product.image_url)
                    ),
                    "item_group_id": parent_group_id
                }
            })

        for variant in variants:

            retailer_id = (
                f"{product.id}_{variant.sku}"
            )

            if retailer_id in used_ids:
                continue

            used_ids.add(retailer_id)

            requests_data.append(
                build_item(
                    product,
                    variant,
                    "CREATE"
                )
            )

    payload = {
        "item_type": "PRODUCT_ITEM",
        "requests": requests_data
    }

    response = requests.post(
        FACEBOOK_GRAPH_URL,
        params={
            "access_token": FACEBOOK_TOKEN
        },
        json=payload
    )

    print(
        "BULK PUSH RESPONSE:",
        response.status_code,
        response.text
    )

    return response.json()


# =========================
# BULK UPDATE
# =========================
def bulk_update_products_to_facebook(
    products_with_variants
):

    requests_data = []

    used_ids = set()

    for product, variants in products_with_variants:

        parent_group_id = (
            product.sku
            if getattr(product, "sku", None)
            else f"GROUP_{product.id}"
        )

        # ✅ PARENT
        if parent_group_id not in used_ids:

            used_ids.add(parent_group_id)

            requests_data.append({
                "method": "UPDATE",
                "retailer_id": parent_group_id,
                "data": {
                    "id": parent_group_id,
                    "title": product.name,
                    "description": product.description or "",
                    "availability": "in stock",
                    "condition": "new",
                    "price": "0.00 INR",
                    "link": f"{BASE_URL}/product/{product.id}",
                    "brand": product.brand or "MyBrand",
                    "image_link": add_cache_buster(
                        get_image_url(product.image_url)
                    ),
                    "item_group_id": parent_group_id
                }
            })

        for variant in variants:

            retailer_id = (
                f"{product.id}_{variant.sku}"
            )

            if retailer_id in used_ids:
                continue

            used_ids.add(retailer_id)

            requests_data.append(
                build_item(
                    product,
                    variant,
                    "UPDATE"
                )
            )

    payload = {
        "item_type": "PRODUCT_ITEM",
        "allow_upsert": True,
        "requests": requests_data
    }

    response = requests.post(
        FACEBOOK_GRAPH_URL,
        params={
            "access_token": FACEBOOK_TOKEN
        },
        json=payload
    )

    print(
        "BULK UPDATE RESPONSE:",
        response.status_code,
        response.text
    )

    return response.json()


# =========================
# BULK DELETE
# =========================
def bulk_delete_products_from_facebook(products_with_variants):

    url = f"https://graph.facebook.com/v25.0/{CATALOG_ID}/items_batch"

    requests_data = []

    for product, variants in products_with_variants:

        parent_group_id = (
            product.sku
            if getattr(product, "sku", None)
            else f"GROUP_{product.id}"
        )

        # ✅ DELETE PARENT
        requests_data.append({
            "method": "DELETE",
            "data": {
                "id": parent_group_id
            }
        })

        for variant in variants:

            retailer_id = f"{product.id}_{variant.sku}"

            requests_data.append({
                "method": "DELETE",
                "data": {
                    "id": retailer_id
                }
            })

    payload = {
        "item_type": "PRODUCT_ITEM",
        "requests": requests_data
    }

    print("BULK DELETE PAYLOAD:", payload)

    res = requests.post(
        url,
        params={"access_token": FACEBOOK_TOKEN},
        json=payload
    )

    print("BULK DELETE RESPONSE:", res.status_code, res.text)

    return res.json()