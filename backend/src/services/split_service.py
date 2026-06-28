"""
Revenue Split Service - Calculates and tracks revenue sharing for co-created content.
"""
import json
import logging
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import and_, select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import AICGException
from src.models.revenue_split import RevenueSplit
from src.models.user import User

logger = logging.getLogger(__name__)

# Default split percentages
PLATFORM_PERCENTAGE = 30.0
CREATOR_PERCENTAGE = 35.0  # Per creator in a 2-creator scenario
SOLO_CREATOR_PERCENTAGE = 70.0


class SplitService:
    """收入分帳服務"""

    async def calculate_split(
        self,
        total_amount_cents: int,
        creator_ids: list[UUID],
        source_type: str = "collaboration",
        source_reference_id: Optional[str] = None,
    ) -> dict:
        """
        計算收入分帳

        Args:
            total_amount_cents: 總金額（美分）
            creator_ids: 參與創作者 ID 列表
            source_type: 收入來源類型
            source_reference_id: 來源關聯 ID

        Returns:
            {
                total_amount_cents,
                platform_percentage,
                platform_amount_cents,
                participants: [{user_id, percentage, amount_cents}]
            }
        """
        if not creator_ids:
            raise AICGException(
                status_code=400,
                error_code="NO_CREATORS",
                message="至少需要一個創作者",
            )

        num_creators = len(creator_ids)
        platform_pct = PLATFORM_PERCENTAGE

        if num_creators == 1:
            # Solo creator: Platform 30% + Creator 70%
            creator_pct = SOLO_CREATOR_PERCENTAGE
            participants = [
                {
                    "user_id": str(creator_ids[0]),
                    "percentage": creator_pct,
                    "amount_cents": round(total_amount_cents * creator_pct / 100),
                    "status": "pending",
                }
            ]
        else:
            # Co-creation: Platform 30% + each creator splits remaining 70%
            creator_pct_each = 70.0 / num_creators
            participants = []
            remaining = round(total_amount_cents * 70 / 100)

            for i, cid in enumerate(creator_ids):
                if i == num_creators - 1:
                    # Last creator gets remaining cent-rounded remainder
                    amount = remaining - sum(p["amount_cents"] for p in participants)
                else:
                    amount = round(total_amount_cents * creator_pct_each / 100)
                participants.append({
                    "user_id": str(cid),
                    "percentage": round(creator_pct_each, 1),
                    "amount_cents": amount,
                    "status": "pending",
                })

        platform_amount = round(total_amount_cents * platform_pct / 100)

        return {
            "total_amount_cents": total_amount_cents,
            "platform_percentage": platform_pct,
            "platform_amount_cents": platform_amount,
            "creator_count": num_creators,
            "participants": participants,
        }

    async def create_split_record(
        self,
        db: AsyncSession,
        user_id: UUID,
        split_data: dict,
        transaction_id: Optional[UUID] = None,
        source_type: str = "collaboration",
        source_reference_id: Optional[UUID] = None,
    ) -> RevenueSplit:
        """創建分帳記錄"""
        total = split_data["total_amount_cents"]
        platform_pct = split_data["platform_percentage"]
        platform_amount = split_data["platform_amount_cents"]
        participants = split_data["participants"]

        record = RevenueSplit(
            transaction_id=transaction_id,
            user_id=user_id,
            source_type=source_type,
            source_reference_id=source_reference_id,
            total_amount_cents=total,
            platform_percentage=platform_pct,
            platform_amount_cents=platform_amount,
            participants=json.dumps(participants, ensure_ascii=False),
            status="pending",
        )
        db.add(record)
        await db.commit()
        await db.refresh(record)
        logger.info(
            f"Revenue split created: id={record.id} total={total} "
            f"platform={platform_amount} participants={len(participants)}"
        )
        return record

    async def settle_split(
        self,
        db: AsyncSession,
        split_id: UUID,
    ) -> RevenueSplit:
        """標記分帳為已結算"""
        result = await db.execute(
            select(RevenueSplit).where(RevenueSplit.id == split_id)
        )
        record = result.scalar_one_or_none()
        if not record:
            raise AICGException(status_code=404, error_code="SPLIT_NOT_FOUND", message="分帳記錄不存在")

        record.status = "settled"
        record.settled_at = datetime.now(timezone.utc).isoformat()
        await db.commit()
        await db.refresh(record)
        return record

    async def get_user_splits(
        self,
        db: AsyncSession,
        user_id: UUID,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[RevenueSplit], int]:
        """獲取用戶相關分帳記錄"""
        # Find splits where user is the initiator OR a participant
        conditions = [RevenueSplit.user_id == user_id]
        if status:
            conditions.append(RevenueSplit.status == status)

        count_query = select(func.count(RevenueSplit.id)).where(and_(*conditions))
        total = (await db.execute(count_query)).scalar()

        query = (
            select(RevenueSplit)
            .where(and_(*conditions))
            .order_by(RevenueSplit.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await db.execute(query)
        records = result.scalars().all()
        return list(records), total or 0


# Singleton
split_service = SplitService()
