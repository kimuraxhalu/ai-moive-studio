"""Pricing plan model - defines available credit packages and subscription tiers"""
from sqlalchemy import Column, String, Integer, Boolean, Text
from src.models.base import BaseModel
import json


class PricingPlan(BaseModel):
    """定價計劃表"""
    __tablename__ = 'pricing_plans'

    name = Column(String(100), nullable=False, comment="計劃名稱 e.g. Free/Creator Pro/Studio")
    plan_type = Column(String(50), nullable=False, default='one_time', comment="類型: one_time/subscription/topup")
    credits = Column(Integer, nullable=False, default=0, comment="獲得的信用點數")
    price_cents = Column(Integer, nullable=False, default=0, comment="價格（美分）")
    price_display = Column(String(20), nullable=False, comment="顯示價格 e.g. $9.99")
    currency = Column(String(3), nullable=False, default='usd', comment="貨幣代碼")
    stripe_price_id = Column(String(255), nullable=True, comment="Stripe Price ID")
    features = Column(Text, nullable=True, comment="JSON 功能列表")
    is_active = Column(Boolean, nullable=False, default=True, comment="是否啟用")
    sort_order = Column(Integer, nullable=False, default=0, comment="排序")
    badge = Column(String(50), nullable=True, comment="徽章 e.g. 推荐/最受欢迎")

    def get_features(self) -> list:
        if self.features:
            try:
                return json.loads(self.features)
            except (json.JSONDecodeError, TypeError):
                return []
        return []

    def set_features(self, features: list) -> None:
        self.features = json.dumps(features, ensure_ascii=False)


__all__ = ['PricingPlan']