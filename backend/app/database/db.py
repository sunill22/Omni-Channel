from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

# ==========================================
# ✅ Load environment variables
# ==========================================
load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME")

DATABASE_URL = f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ==========================================
# ✅ Engine
# ==========================================
engine = create_engine(
    DATABASE_URL,
    echo=True
)

# ==========================================
# ✅ Session
# ==========================================
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# ==========================================
# ✅ Base
# ==========================================
Base = declarative_base()

# ✅ ADD THIS
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
# ==========================================
# 🔥 IMPORT ALL MODELS HERE (VERY IMPORTANT)
# ==========================================
#from app.models.product import Product
#from app.models.variant import Variant
#from app.models.platform_sync_logs import PlatformSyncLog   # ✅ your fixed model


# ==========================================
# 🔥 CREATE TABLES
# ==========================================
def init_db():
    Base.metadata.create_all(bind=engine)

