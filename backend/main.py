from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database.db import engine, Base

# ==========================================
# 🔥 IMPORT ALL MODELS (VERY IMPORTANT)
# ==========================================
from app.models.product import Product
from app.models.variant import Variant
from app.models.user import User
# from app.models.platform_sync_logs import PlatformSyncLog   # ✅ (kept as is)
from app.models.order import Order

# ==========================================
# IMPORT ROUTERS
# ==========================================
from app.routes import product_routes
from app.routes import auth_routes
from app.routes import category_routes
from app.routes import shopify_routes
from app.routes.variant_routes import router as variant_router
from app.routes.telegram_routes import router as telegram_router
from app.routes import webhook_routes
from app.routes.whatsapp_routes import router as whatsapp_router
from app.routes.stripe_routes import router as stripe_router
from app.routes import facebook_routes

# ==========================================
# ✅ Initialize FastAPI App
# ==========================================
app = FastAPI(
    title="Omni Platform API",
    description="Backend API for Omni Commerce Platform",
    version="1.0.0"
)

# ==========================================
# ✅ CORS (Allow React Frontend)
# ==========================================
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# 🔥 CREATE TABLES
# ==========================================
Base.metadata.create_all(bind=engine)

# ==========================================
# 🔥 Mount Static Uploads Folder
# ==========================================
app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads"
)

# ==========================================
# ✅ Include Routers
# ==========================================
app.include_router(
    auth_routes.router,
    tags=["Authentication"]
)

app.include_router(
    product_routes.router,
    tags=["Products"]
)

app.include_router(
    telegram_router,
    prefix="/telegram",
    tags=["Telegram"]
)

app.include_router(
    category_routes.router,
    tags=["Categories"]
)

app.include_router(variant_router)

app.include_router(
    shopify_routes.router,
    tags=["Shopify"]
)

app.include_router(
    webhook_routes.router,
    tags=["Webhooks"]
)

# ==========================================
# 🔥 ✅ ADD THIS (VERY IMPORTANT)
# ==========================================
app.include_router(
    whatsapp_router,
    prefix="/whatsapp",   # 👈 IMPORTANT
    tags=["WhatsApp"]
)

app.include_router(facebook_routes.router)

# ==========================================
# 🔥 ✅ ADD STRIPE ROUTER (THIS WAS MISSING)
# ==========================================
from app.routes.stripe_routes import router as stripe_router

app.include_router(
    stripe_router,
    prefix="/stripe",
    tags=["Stripe Payments"]
)

# ==========================================
# ✅ Root Test Route
# ==========================================
@app.get("/")
def root():
    return {
        "message": "FastAPI connected to MySQL successfully 🚀",
        "service": "Omni Platform Backend",
        "status": "running"
    }

@app.get("/publish-status")
def publish_status():
    return {"status": "ok"}

# =========================
# ✅ STRIPE SUCCESS PAGE
# =========================
@app.get("/success")
def payment_success():
    return {
        "message": "✅ Payment successful!",
        "status": "success"
    }


# =========================
# ❌ STRIPE CANCEL PAGE
# =========================
@app.get("/cancel")
def payment_cancel():
    return {
        "message": "❌ Payment cancelled",
        "status": "cancelled"
    }
