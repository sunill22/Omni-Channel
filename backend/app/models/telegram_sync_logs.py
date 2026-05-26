from sqlalchemy import Column, Integer, String, BigInteger, Text, TIMESTAMP
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.sql import func
from app.database.db import Base


class TelegramSyncLogs(Base):
    __tablename__ = "telegram_sync_logs"

    id = Column(Integer, primary_key=True, index=True)

    product_id = Column(Integer, nullable=True)
    variant_id = Column(Integer, nullable=True)

    chat_id = Column(BigInteger, nullable=True)
    message_id = Column(BigInteger, nullable=True)

    platform = Column(String(50), default="telegram")

    action = Column(String(50))  # PUSH / UPDATE / DELETE
    sync_status = Column(String(50))  # SUCCESS / FAILED

    error_message = Column(Text, nullable=True)

    request_payload = Column(JSON, nullable=True)
    response_payload = Column(JSON, nullable=True)

    created_at = Column(TIMESTAMP, server_default=func.now())
    last_sync_at = Column(TIMESTAMP, nullable=True)