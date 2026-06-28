"""Credit transaction model - tracks all credit movements"""
from sqlalchemy import Column, String, Integer, BigInteger, ForeignKey, Text, Index
from sqlalchemy.dialects.postgresql import UUID
from src.models.base import BaseModel


class CreditTransaction(BaseModel):
    """信用點交易記錄"""
    __tablename__ = 'credit_transactions'

    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True, comment="用戶ID")
    amount = Column(Integer, nullable=False, comment="金額（正=充值，負=消耗）")
    transaction_type = Column(String(50), nullable=False, comment="類型: purchase/generation/refund/bonus/admin_adjust")
    balance_before = Column(Integer, nullable=False, default=0, comment="交易前餘額")
    balance_after = Column(Integer, nullable=False, default=0, comment="交易後餘額")
    stripe_payment_intent_id = Column(String(255), nullable=True, comment="Stripe PaymentIntent ID")
    description = Column(Text, nullable=True, comment="交易描述")
    reference_type = Column(String(50), nullable=True, comment="關聯類型: generation/project/etc")
    reference_id = Column(UUID(as_uuid=True), nullable=True, comment="關聯記錄ID")

    __table_args__ = (
        Index('ix_credit_transactions_user_type', 'user_id', 'transaction_type'),
        Index('ix_credit_transactions_stripe', 'stripe_payment_intent_id'),
    )


__all__ = ['CreditTransaction']