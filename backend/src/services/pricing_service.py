"""
Pricing Service - Manages pricing plans and cost calculations.
"""
import json
import logging
from typing import Optional

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.pricing_plan import PricingPlan

logger = logging.getLogger(__name__)


class PricingService:
    """定價管理服務"""

    DEFAULT_PLANS = [
        {
            "name": "Free",
            "plan_type": "one_time",
            "credits": 50,
            "price_cents": 0,
            "price_display": "Free",
            "features": json.dumps(["50 信用點（一次性）", "720p 輸出", "標準隊列", "帶浮水印"], ensure_ascii=False),
            "sort_order": 0,
            "badge": None,
        },
        {
            "name": "Creator Pro",
            "plan_type": "subscription",
            "credits": 1000,
            "price_cents": 2900,
            "price_display": "$29/mo",
            "features": json.dumps(["每月 1000 信用點", "4K 輸出", "優先隊列", "無浮水印", "Pro 模型"], ensure_ascii=False),
            "sort_order": 1,
            "badge": "最受歡迎",
        },
        {
            "name": "Studio",
            "plan_type": "subscription",
            "credits": 0,
            "price_cents": 9900,
            "price_display": "$99/mo",
            "features": json.dumps(["無限信用點", "4K 輸出", "API 訪問", "團隊協作", "優先支持"], ensure_ascii=False),
            "sort_order": 2,
            "badge": "專業之選",
        },
        {
            "name": "Extra Credits",
            "plan_type": "topup",
            "credits": 500,
            "price_cents": 1000,
            "price_display": "$10",
            "features": json.dumps(["500 額外信用點", "永不過期"], ensure_ascii=False),
            "sort_order": 3,
            "badge": None,
        },
    ]

    COST_MATRIX = {
        "image": 5,
        "video": 25,
        "audio": 3,
        "export": 10,
    }

    async def get_active_plans(self, db: AsyncSession) -> list[PricingPlan]:
        """獲取所有啟用的定價計劃"""
        result = await db.execute(
            select(PricingPlan)
            .where(PricingPlan.is_active == True)
            .order_by(PricingPlan.sort_order)
        )
        return list(result.scalars().all())

    async def get_plan_by_name(self, db: AsyncSession, name: str) -> Optional[PricingPlan]:
        """按名稱獲取計劃"""
        result = await db.execute(
            select(PricingPlan).where(
                and_(PricingPlan.name == name, PricingPlan.is_active == True)
            )
        )
        return result.scalar_one_or_none()

    async def seed_default_plans(self, db: AsyncSession) -> int:
        """初始化默認定價計劃（如無數據）"""
        result = await db.execute(select(PricingPlan).limit(1))
        existing = result.scalar_one_or_none()
        if existing:
            return 0  # Already seeded

        count = 0
        for plan_data in self.DEFAULT_PLANS:
            plan = PricingPlan(**plan_data)
            db.add(plan)
            count += 1
        await db.commit()
        logger.info(f"Seeded {count} default pricing plans")
        return count

    def calculate_cost(self, generation_type: str, count: int = 1) -> dict:
        """計算生成成本"""
        cost_per_unit = self.COST_MATRIX.get(generation_type, 0)
        if cost_per_unit == 0:
            valid_types = list(self.COST_MATRIX.keys())
            raise ValueError(f"Invalid generation type '{generation_type}'. Valid: {valid_types}")

        total = cost_per_unit * count
        return {
            "generation_type": generation_type,
            "cost_per_unit": cost_per_unit,
            "count": count,
            "total_cost": total,
        }

    def get_cost_matrix(self) -> dict:
        """獲取完整成本表"""
        return {
            "matrix": self.COST_MATRIX,
            "currency": "credits",
            "note": "每次生成消耗的信用點數",
        }


# Singleton
pricing_service = PricingService()
