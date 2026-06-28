"""Pricing API schemas"""
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field


class PricingPlanResponse(BaseModel):
    """定價計劃響應"""
    id: str
    name: str
    plan_type: str
    credits: int
    price_cents: int
    price_display: str
    currency: str
    features: list
    is_active: bool
    sort_order: int
    badge: Optional[str] = None


class CostMatrixResponse(BaseModel):
    """成本表響應"""
    matrix: dict
    currency: str
    note: str


class CostEstimateRequest(BaseModel):
    """成本估算請求"""
    generation_type: str = Field(..., description="生成類型: image/video/audio/export")
    count: int = Field(1, ge=1, le=100, description="數量")


class SplitCalculateRequest(BaseModel):
    """分帳計算請求"""
    total_amount_cents: int = Field(..., ge=0, description="總金額（美分）")
    creator_ids: list[str] = Field(..., min_length=1, max_length=10, description="創作者 ID 列表")
    source_type: str = Field("collaboration", description="來源類型")


class SplitCalculateResponse(BaseModel):
    """分帳計算響應"""
    total_amount_cents: int
    platform_percentage: float
    platform_amount_cents: int
    creator_count: int
    participants: list