"""
Credit Service - Manages user credit balance, transactions, and consumption tracking.
Central service used by Stripe, generation, and split systems.
"""
import logging
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional
from uuid import UUID

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import AICGException
from src.models.credit_transaction import CreditTransaction
from src.models.user import User

logger = logging.getLogger(__name__)

# Cost constants (credits per generation type)
COST_IMAGE = 5
COST_VIDEO = 25
COST_AUDIO = 3
COST_EXPORT = 10


class CreditService:
    """信用點管理服務"""

    @staticmethod
    async def get_balance(db: AsyncSession, user_id: UUID) -> int:
        """獲取用戶當前信用點餘額"""
        result = await db.execute(
            select(User.credit_balance).where(User.id == user_id)
        )
        row = result.scalar_one_or_none()
        if row is None:
            raise AICGException(status_code=404, error_code="USER_NOT_FOUND", message="用戶不存在")
        return row

    @staticmethod
    async def add_credits(
        db: AsyncSession,
        user_id: UUID,
        amount: int,
        transaction_type: str = "purchase",
        stripe_payment_intent_id: Optional[str] = None,
        description: Optional[str] = None,
        reference_type: Optional[str] = None,
        reference_id: Optional[UUID] = None,
    ) -> CreditTransaction:
        """增加信用點（充值/獎勵/退款）"""
        if amount <= 0:
            raise AICGException(status_code=400, error_code="INVALID_AMOUNT", message="增加金額必須為正數")

        # Get current balance
        result = await db.execute(
            select(User).where(User.id == user_id).with_for_update()
        )
        user = result.scalar_one_or_none()
        if user is None:
            raise AICGException(status_code=404, error_code="USER_NOT_FOUND", message="用戶不存在")

        balance_before = user.credit_balance
        balance_after = balance_before + amount

        # Update user balance
        user.credit_balance = balance_after
        if transaction_type == "purchase":
            user.total_credits_purchased += amount

        # Create transaction record
        transaction = CreditTransaction(
            user_id=user_id,
            amount=amount,
            transaction_type=transaction_type,
            balance_before=balance_before,
            balance_after=balance_after,
            stripe_payment_intent_id=stripe_payment_intent_id,
            description=description,
            reference_type=reference_type,
            reference_id=reference_id,
        )
        db.add(transaction)
        await db.commit()
        await db.refresh(transaction)
        logger.info(f"Credits added: user={user_id} amount={amount} type={transaction_type} balance={balance_after}")
        return transaction

    @staticmethod
    async def deduct_credits(
        db: AsyncSession,
        user_id: UUID,
        amount: int,
        transaction_type: str = "generation",
        description: Optional[str] = None,
        reference_type: Optional[str] = None,
        reference_id: Optional[UUID] = None,
    ) -> CreditTransaction:
        """扣除信用點（生成消耗）"""
        if amount <= 0:
            raise AICGException(status_code=400, error_code="INVALID_AMOUNT", message="扣除金額必須為正數")

        # Get current balance with lock
        result = await db.execute(
            select(User).where(User.id == user_id).with_for_update()
        )
        user = result.scalar_one_or_none()
        if user is None:
            raise AICGException(status_code=404, error_code="USER_NOT_FOUND", message="用戶不存在")

        balance_before = user.credit_balance

        # Check sufficient balance
        if balance_before < amount:
            raise AICGException(
                status_code=402,  # Payment Required
                error_code="INSUFFICIENT_CREDITS",
                message=f"信用點不足。需要 {amount}，當前 {balance_before}",
                details={
                    "required": amount,
                    "available": balance_before,
                    "shortfall": amount - balance_before,
                },
            )

        balance_after = balance_before - amount
        user.credit_balance = balance_after

        # Create transaction record (negative amount for deduction)
        transaction = CreditTransaction(
            user_id=user_id,
            amount=-amount,
            transaction_type=transaction_type,
            balance_before=balance_before,
            balance_after=balance_after,
            description=description or f"消耗 {amount} 信用點",
            reference_type=reference_type,
            reference_id=reference_id,
        )
        db.add(transaction)
        await db.commit()
        await db.refresh(transaction)
        logger.info(f"Credits deducted: user={user_id} amount={amount} type={transaction_type} balance={balance_after}")
        return transaction

    @staticmethod
    async def get_transaction_history(
        db: AsyncSession,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0,
        transaction_type: Optional[str] = None,
    ) -> tuple[list[CreditTransaction], int]:
        """獲取交易歷史"""
        conditions = [CreditTransaction.user_id == user_id]
        if transaction_type:
            conditions.append(CreditTransaction.transaction_type == transaction_type)

        # Count total
        count_query = select(func.count(CreditTransaction.id)).where(and_(*conditions))
        total = (await db.execute(count_query)).scalar()

        # Get records
        query = (
            select(CreditTransaction)
            .where(and_(*conditions))
            .order_by(CreditTransaction.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await db.execute(query)
        transactions = result.scalars().all()
        return list(transactions), total or 0

    @staticmethod
    async def estimate_cost(
        generation_type: str,
        count: int = 1,
    ) -> dict:
        """估算生成成本"""
        cost_per_unit = {
            "image": COST_IMAGE,
            "video": COST_VIDEO,
            "audio": COST_AUDIO,
            "export": COST_EXPORT,
        }.get(generation_type, COST_IMAGE)

        total = cost_per_unit * count
        return {
            "generation_type": generation_type,
            "cost_per_unit": cost_per_unit,
            "count": count,
            "total_cost": total,
        }

    @staticmethod
    async def ensure_sufficient_balance(
        db: AsyncSession,
        user_id: UUID,
        required_credits: int,
    ) -> bool:
        """檢查並確保餘額充足（不扣除，僅檢查）"""
        balance = await CreditService.get_balance(db, user_id)
        if balance < required_credits:
            raise AICGException(
                status_code=402,
                error_code="INSUFFICIENT_CREDITS",
                message=f"信用點不足。需要 {required_credits}，當前 {balance}",
                details={
                    "required": required_credits,
                    "available": balance,
                    "shortfall": required_credits - balance,
                },
            )
        return True


# Singleton instance
credit_service = CreditService()
