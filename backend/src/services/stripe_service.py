"""
Stripe Service - Payment integration with Stripe Checkout and Webhooks.
Requires STRIPE_SECRET_KEY and STRIPE_WEBHOOK_SECRET in environment.

SETUP REQUIRED (by Kimura):
1. Create Stripe account: https://dashboard.stripe.com/register
2. Get API keys: https://dashboard.stripe.com/apikeys
3. Set env vars: STRIPE_SECRET_KEY, STRIPE_PUBLISHABLE_KEY, STRIPE_WEBHOOK_SECRET
4. For webhook dev: stripe listen --forward-to localhost:8000/api/v1/payments/webhook
"""
import logging
import os
from decimal import Decimal
from typing import Optional
from uuid import UUID

import stripe
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.exceptions import AICGException
from src.models.user import User
from src.services.credit_service import credit_service

logger = logging.getLogger(__name__)

# Stripe configuration
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")
STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY", "")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "")
STRIPE_CURRENCY = "usd"

# Price IDs from Stripe dashboard (set after creating products)
STRIPE_PRICE_MAP = {}  # {plan_name: price_id} populated at runtime from db


def is_stripe_configured() -> bool:
    """Check if Stripe API keys are available"""
    return bool(STRIPE_SECRET_KEY and STRIPE_PUBLISHABLE_KEY)


class StripeService:
    """Stripe 支付整合服務"""

    def __init__(self):
        if is_stripe_configured():
            stripe.api_key = STRIPE_SECRET_KEY

    async def create_checkout_session(
        self,
        user_id: UUID,
        user_email: str,
        price_cents: int,
        credits: int,
        plan_name: str,
        success_url: str,
        cancel_url: str,
        stripe_price_id: Optional[str] = None,
    ) -> dict:
        """
        創建 Stripe Checkout Session

        Args:
            user_id: 用戶 UUID
            user_email: 用戶 Email
            price_cents: 價格（美分）
            credits: 購買的信用點數
            plan_name: 計劃名稱
            success_url: 支付成功回調 URL
            cancel_url: 支付取消回調 URL
            stripe_price_id: 可選的 Stripe Price ID
        """
        if not is_stripe_configured():
            raise AICGException(
                status_code=503,
                error_code="STRIPE_NOT_CONFIGURED",
                message="Stripe 尚未配置。請聯系管理員設置支付系統。",
            )

        metadata = {
            "user_id": str(user_id),
            "credits": str(credits),
            "plan_name": plan_name,
        }

        # Create or retrieve Stripe customer
        customer = await self._get_or_create_customer(user_id, user_email)

        # Build line items
        if stripe_price_id:
            line_items = [{"price": stripe_price_id, "quantity": 1}]
        else:
            # One-time custom amount
            line_items = [{
                "price_data": {
                    "currency": STRIPE_CURRENCY,
                    "product_data": {
                        "name": plan_name,
                        "description": f"{credits} 信用點",
                    },
                    "unit_amount": price_cents,
                },
                "quantity": 1,
            }]

        try:
            session = stripe.checkout.Session.create(
                customer=customer.id,
                customer_email=user_email if not customer else None,
                line_items=line_items,
                mode="payment",
                success_url=success_url,
                cancel_url=cancel_url,
                metadata=metadata,
                payment_intent_data={
                    "metadata": metadata,
                },
            )
            logger.info(f"Stripe checkout created: session={session.id} user={user_id} amount={price_cents}")
            return {
                "session_id": session.id,
                "session_url": session.url,
                "publishable_key": STRIPE_PUBLISHABLE_KEY,
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe checkout failed: {e}")
            raise AICGException(
                status_code=502,
                error_code="STRIPE_ERROR",
                message=f"支付服務異常: {str(e)[:100]}",
            )

    async def handle_webhook(self, payload: bytes, sig_header: str) -> dict:
        """
        處理 Stripe Webhook

        Returns dict with event_type and metadata for the caller to act on
        """
        if not is_stripe_configured():
            raise AICGException(status_code=503, error_code="STRIPE_NOT_CONFIGURED", message="Stripe 尚未配置")

        if not STRIPE_WEBHOOK_SECRET:
            logger.warning("STRIPE_WEBHOOK_SECRET not set, skipping signature verification")
            event = stripe.Event.construct_from(json.loads(payload), stripe.api_key)
        else:
            try:
                event = stripe.Webhook.construct_event(payload, sig_header, STRIPE_WEBHOOK_SECRET)
            except stripe.error.SignatureVerificationError:
                logger.error("Stripe webhook signature verification failed")
                raise AICGException(status_code=400, error_code="INVALID_SIGNATURE", message="Webhook 簽名驗證失敗")

        event_type = event["type"]
        data = event["data"]["object"]
        logger.info(f"Stripe webhook received: {event_type} id={data.get('id')}")

        # Handle specific event types
        if event_type == "checkout.session.completed":
            return await self._handle_checkout_completed(data)
        elif event_type == "payment_intent.succeeded":
            return {"event_type": event_type, "handled": False, "reason": "handled_by_checkout"}
        elif event_type == "payment_intent.payment_failed":
            return {"event_type": event_type, "handled": True, "payment_intent_id": data.get("id")}
        elif event_type == "customer.subscription.updated":
            return await self._handle_subscription_updated(data)
        elif event_type == "customer.subscription.deleted":
            return {"event_type": event_type, "handled": True, "subscription_id": data.get("id")}
        else:
            logger.debug(f"Unhandled webhook event: {event_type}")
            return {"event_type": event_type, "handled": False}

    async def _get_or_create_customer(self, user_id: UUID, email: str) -> object:
        """獲取或創建 Stripe Customer"""
        # Check if user already has a stripe customer
        from src.core.database import get_async_db

        async with get_async_db() as db:
            result = await db.execute(
                select(User.stripe_customer_id).where(User.id == user_id)
            )
            row = result.scalar_one_or_none()
            existing_id = row[0] if row else None

            if existing_id:
                try:
                    return stripe.Customer.retrieve(existing_id)
                except stripe.error.StripeError:
                    pass  # Customer may have been deleted, create new one

        # Create new customer
        customer = stripe.Customer.create(
            email=email,
            metadata={"user_id": str(user_id)},
        )

        # Save customer ID
        async with get_async_db() as db:
            result = await db.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            if user:
                user.stripe_customer_id = customer.id
                await db.commit()

        return customer

    async def _handle_checkout_completed(self, session: dict) -> dict:
        """Handle checkout.session.completed - grant credits"""
        metadata = session.get("metadata", {})
        user_id_str = metadata.get("user_id")
        credits_str = metadata.get("credits")

        if not user_id_str or not credits_str:
            logger.warning(f"Missing metadata in checkout session {session.get('id')}")
            return {"event_type": "checkout.session.completed", "handled": False, "reason": "missing_metadata"}

        try:
            user_id = UUID(user_id_str)
            credits = int(credits_str)
        except (ValueError, TypeError):
            logger.error(f"Invalid metadata: user_id={user_id_str} credits={credits_str}")
            return {"event_type": "checkout.session.completed", "handled": False, "reason": "invalid_metadata"}

        # Check if already processed
        intent_id = session.get("payment_intent")
        if not intent_id:
            return {"event_type": "checkout.session.completed", "handled": False, "reason": "no_payment_intent"}

        # Grant credits via credit service
        async with get_async_db() as db:
            try:
                transaction = await credit_service.add_credits(
                    db=db,
                    user_id=user_id,
                    amount=credits,
                    transaction_type="purchase",
                    stripe_payment_intent_id=intent_id,
                    description=f"Stripe 支付: {session.get('amount_total', 0) // 100} {session.get('currency', 'usd').upper()}",
                )
                logger.info(f"Credits granted: user={user_id} credits={credits} intent={intent_id}")
                return {
                    "event_type": "checkout.session.completed",
                    "handled": True,
                    "user_id": str(user_id),
                    "credits": credits,
                    "amount": session.get("amount_total", 0),
                    "currency": session.get("currency", "usd"),
                    "transaction_id": str(transaction.id),
                }
            except Exception as e:
                logger.error(f"Failed to grant credits: {e}")
                return {"event_type": "checkout.session.completed", "handled": False, "reason": str(e)[:100]}

    async def _handle_subscription_updated(self, subscription: dict) -> dict:
        """Handle subscription updates"""
        metadata = subscription.get("metadata", {})
        user_id_str = metadata.get("user_id") or subscription.get("customer", "")
        # Subscription logic handled separately (monthly credit refresh)
        return {"event_type": "customer.subscription.updated", "handled": True}


# Singleton
stripe_service = StripeService()


# Import at bottom to avoid circular import
import json
from sqlalchemy import select