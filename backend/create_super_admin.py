from app.database.db import SessionLocal
from app.models.user import User
from app.utils.hashing import hash_password

db = SessionLocal()

admin = User(
    name="Super Admin",
    email="superadmin@omni.com",
    password=hash_password("admin123"),
    role="SUPER_ADMIN"
)

db.add(admin)
db.commit()

print("Super Admin Created")