from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from app.database.db import Base


class PlatformSyncLog(Base):

    __tablename__ = "platform_sync_logs"

    id = Column(Integer, primary_key=True, index=True)

    product_id = Column(Integer, ForeignKey("product.id"), nullable=False)
    platform_id = Column(Integer, nullable=False)

    platform_product_id = Column(String(255), nullable=True)
    platform_variant_id = Column(String(255), nullable=True)

    # ✅ success / failed / pending
    sync_status = Column(String(50), nullable=False)

    # ✅ auto timestamp when record created
    last_sync_at = Column(TIMESTAMP, server_default=func.now())

    # ✅ only set when success
    last_success_at = Column(TIMESTAMP, nullable=True)

    error_message = Column(Text, nullable=True)

    request_payload = Column(Text, nullable=True)
    response_payload = Column(Text, nullable=True)

    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, onupdate=func.now())

    # ✅ soft delete support
    deleted_at = Column(TIMESTAMP, nullable=True)