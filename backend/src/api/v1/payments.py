"""
Payments API Routes - Stripe checkout, webhook, and pricing endpoints
"""
import logging
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas.payments import (
    CreateCheckoutRequest,
    CreateCheckoutResponse,
    BalanceResponse,
    TransactionResponse,
    CreditEstimateResponse,
)
from src.api.schemas.credits import (
    PricingPlanResponse,
    CostMatrixResponse,
    CostEstimateRequest,
    SplitCalculateRequest,
    SplitCalculateResponse,
)
from src.core.database import get_db
from src.core.exceptions import AICGException
from src.services.stripe_service import stripe_service, is_stripe_configured, STRIPE_PUBLISHABLE_KEY
from src.services.credit_service import credit_service
from src.services.pricing_service import pricing_service
from src.services.split_service import split_service

logger = logging.getLogger(__name__)
router = APIRouter()


# ============================================================
# Health / Status
# ============================================================

@router.get("/payments/status", tags=["支付"])
async def payment_status():
    """支付系統狀態"""
    return {
        "stripe_configured": is_stripe_configured(),
        "stripe_publishable_key_set": bool(STRIPE_PUBLISHABLE_KEY),
    }


# ============================================================
# Checkout
# ============================================================

@router.post(
    "/payments/create-checkout",
    response_model=CreateCheckoutResponse,
    tags=["支付"],
    summary="創建 Stripe Checkout Session",
)
async def create_checkout(
    req: CreateCheckoutRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """創建 Stripe 支付會話"""
    # Get current user from token (simplified - in production use auth middleware)
    user_id = getattr(request.state, "user_id", None)
    user_email = getattr(request.state, "user_email", None)

    if not user_id:
        raise AICGException(status_code=401, error_code="UNAUTHORIZED", message="請先登入")

    result = await stripe_service.create_checkout_session(
        user_id=UUID(user_id),
        user_email=user_email or "",
        price_cents=req.price_cents,
        credits=req.credits,
        plan_name=req.plan_name,
        success_url=req.success_url,
        cancel_url=req.cancel_url,
        stripe_price_id=req.stripe_price_id,
    )
    return result


# ============================================================
# Webhook
# ============================================================

@router.post("/payments/webhook", tags=["支付"])
async def stripe_webhook(
    request: Request,
    stripe_signature: Optional[str] = Header(None, alias="stripe-signature"),
):
    """Stripe Webhook 回調"""
    payload = await request.body()
    sig_header = stripe_signature or ""
    result = await stripe_service.handle_webhook(payload, sig_header)
    return result


# ============================================================
# Credits
# ============================================================

@router.get(
    "/credits/balance",
    response_model=BalanceResponse,
    tags=["信用點"],
    summary="獲取信用點餘額",
)
async def get_balance(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """獲取當前用戶信用點餘額"""
    user_id = getattr(request.state, "user_id", None)
    if not user_id:
        raise AICGException(status_code=401, error_code="UNAUTHORIZED", message="請先登入")

    balance = await credit_service.get_balance(db, UUID(user_id))
    from sqlalchemy import select
    from src.models.user import User
    result = await db.execute(select(User).where(User.id == UUID(user_id)))
    user = result.scalar_one_or_none()

    return BalanceResponse(
        balance=balance,
        total_purchased=user.total_credits_purchased if user else 0,
        subscription_plan=user.subscription_plan if user else None,
        subscription_end=user.subscription_end.isoformat() if user and user.subscription_end else None,
    )


@router.get(
    "/credits/history",
    tags=["信用點"],
    summary="獲取交易歷史",
)
async def get_transaction_history(
    request: Request,
    limit: int = 50,
    offset: int = 0,
    transaction_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """獲取信用點交易歷史"""
    user_id = getattr(request.state, "user_id", None)
    if not user_id:
        raise AICGException(status_code=401, error_code="UNAUTHORIZED", message="請先登入")

    transactions, total = await credit_service.get_transaction_history(
        db, UUID(user_id), limit, offset, transaction_type
    )

    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "transactions": [
            TransactionResponse(
                id=str(t.id),
                amount=t.amount,
                transaction_type=t.transaction_type,
                balance_before=t.balance_before,
                balance_after=t.balance_after,
                description=t.description,
                stripe_payment_intent_id=t.stripe_payment_intent_id,
                reference_type=t.reference_type,
                reference_id=str(t.reference_id) if t.reference_id else None,
                created_at=t.created_at.isoformat() if t.created_at else "",
            )
            for t in transactions
        ],
    }


@router.get(
    "/credits/estimate",
    response_model=CreditEstimateResponse,
    tags=["信用點"],
    summary="估算生成成本",
)
async def estimate_cost(
    generation_type: str = "image",
    count: int = 1,
):
    """估算指定生成類型的信用點消耗"""
    return await credit_service.estimate_cost(generation_type, count)


# ============================================================
# Pricing
# ============================================================

@router.get(
    "/pricing/plans",
    response_model=list[PricingPlanResponse],
    tags=["定價"],
    summary="獲取定價計劃列表",
)
async def get_pricing_plans(
    db: AsyncSession = Depends(get_db),
):
    """獲取所有啟用的定價計劃"""
    plans = await pricing_service.get_active_plans(db)
    return [
        PricingPlanResponse(
            id=str(p.id),
            name=p.name,
            plan_type=p.plan_type,
            credits=p.credits,
            price_cents=p.price_cents,
            price_display=p.price_display,
            currency=p.currency,
            features=p.get_features(),
            is_active=p.is_active,
            sort_order=p.sort_order,
            badge=p.badge,
        )
        for p in plans
    ]


@router.get(
    "/pricing/costs",
    response_model=CostMatrixResponse,
    tags=["定價"],
    summary="獲取成本表",
)
async def get_cost_matrix():
    """獲取生成類型對應的成本矩陣"""
    return pricing_service.get_cost_matrix()


@router.post(
    "/pricing/estimate",
    tags=["定價"],
    summary="計算生成成本",
)
async def calculate_cost(req: CostEstimateRequest):
    """計算指定類型和數量的生成成本"""
    result = pricing_service.calculate_cost(req.generation_type, req.count)
    return result


# ============================================================
# Split
# ============================================================

@router.post(
    "/split/calculate",
    response_model=SplitCalculateResponse,
    tags=["分帳"],
    summary="計算收入分帳",
)
async def calculate_split(req: SplitCalculateRequest):
    """計算合作創作的收入分帳比例"""
    creator_uuids = [UUID(cid) for cid in req.creator_ids]
    result = await split_service.calculate_split(
        total_amount_cents=req.total_amount_cents,
        creator_ids=creator_uuids,
        source_type=req.source_type,
    )
    return result


@router.get(
    "/split/records",
    tags=["分帳"],
    summary="獲取分帳記錄",
)
async def get_split_records(
    request: Request,
    status: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """獲取用戶的分帳記錄"""
    user_id = getattr(request.state, "user_id", None)
    if not user_id:
        raise AICGException(status_code=401, error_code="UNAUTHORIZED", message="請先登入")

    records, total = await split_service.get_user_splits(
        db, UUID(user_id), status, limit, offset
    )

    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "records": [
            {
                "id": str(r.id),
                "source_type": r.source_type,
                "total_amount_cents": r.total_amount_cents,
                "platform_percentage": r.platform_percentage,
                "platform_amount_cents": r.platform_amount_cents,
                "participants": r.get_participants(),
                "status": r.status,
                "created_at": r.created_at.isoformat() if r.created_at else "",
            }
            for r in records
        ],
    }