"""Revenue split model - tracks revenue sharing for co-created content"""
from sqlalchemy import Column, String, Integer, Float, ForeignKey, Text, JSON, Index
from sqlalchemy.dialects.postgresql import UUID
from src.models.base import BaseModel


class RevenueSplit(BaseModel):
    """收入分帳記錄"""
    __tablename__ = 'revenue_splits'

    transaction_id = Column(UUID(as_uuid=True), ForeignKey('credit_transactions.id', ondelete='SET NULL'), nullable=True, comment="關聯交易ID")
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True, comment="發起用戶ID")
    source_type = Column(String(50), nullable=False, comment="收入來源: collaboration/co_creation/referral")
    source_reference_id = Column(UUID(as_uuid=True), nullable=True, comment="來源記錄ID (e.g. project_id)")
    total_amount_cents = Column(Integer, nullable=False, default=0, comment="總金額（美分）")
    platform_percentage = Column(Float, nullable=False, default=30.0, comment="平台抽成百分比")
    platform_amount_cents = Column(Integer, nullable=False, default=0, comment="平台收入（美分）")
    participants = Column(JSON, nullable=True, comment="參與者分帳: [{user_id, percentage, amount_cents, status}]")
    status = Column(String(20), nullable=False, default='pending', comment="狀態: pending/settled/disputed")
    settled_at = Column(String(30), nullable=True, comment="結算時間 (ISO datetime)")

    __table_args__ = (
        Index('ix_revenue_splits_user_status', 'user_id', 'status'),
    )

    def get_participants(self) -> list:
        if self.participants and isinstance(self.participants, list):
            return self.participants
        return []


__all__ = ['RevenueSplit']