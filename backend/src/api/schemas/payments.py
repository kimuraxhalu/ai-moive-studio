"""Payment API schemas"""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class CreateCheckoutRequest(BaseModel):
    """創建 Stripe Checkout 請求"""
    plan_name: str = Field(..., description="計劃名稱")
    price_cents: int = Field(..., ge=0, description="價格（美分）")
    credits: int = Field(..., ge=0, description="信用點數")
    success_url: str = Field(..., description="支付成功回調 URL")
    cancel_url: str = Field("/pricing", description="支付取消回調 URL")
    stripe_price_id: Optional[str] = Field(None, description="Stripe Price ID")


class CreateCheckoutResponse(BaseModel):
    """創建 Stripe Checkout 響應"""
    session_id: str
    session_url: str
    publishable_key: str


class BalanceResponse(BaseModel):
    """信用點餘額響應"""
    balance: int
    total_purchased: int
    subscription_plan: Optional[str] = None
    subscription_end: Optional[str] = None


class TransactionResponse(BaseModel):
    """交易記錄響應"""
    id: str
    amount: int
    transaction_type: str
    balance_before: int
    balance_after: int
    description: Optional[str] = None
    stripe_payment_intent_id: Optional[str] = None
    reference_type: Optional[str] = None
    reference_id: Optional[str] = None
    created_at: str


class CreditEstimateResponse(BaseModel):
    """信用點估算響應"""
    generation_type: str
    cost_per_unit: int
    count: int
    total_cost: int