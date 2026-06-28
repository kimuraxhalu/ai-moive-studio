"""add monetization tables (credits, pricing, revenue_split)

Revision ID: 030
Revises: 029
Create Date: 2026-06-29 00:30:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '030'
down_revision = '029'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add credit fields to users table
    op.add_column('users', sa.Column('credit_balance', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('users', sa.Column('total_credits_purchased', sa.BigInteger(), nullable=False, server_default='0'))
    op.add_column('users', sa.Column('stripe_customer_id', sa.String(length=255), nullable=True))
    op.add_column('users', sa.Column('subscription_plan', sa.String(length=50), nullable=True))
    op.add_column('users', sa.Column('subscription_end', sa.DateTime(timezone=True), nullable=True))

    # Create credit_transactions table
    op.create_table('credit_transactions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('amount', sa.Integer(), nullable=False, comment='金額（正=充值，負=消耗）'),
        sa.Column('transaction_type', sa.String(length=50), nullable=False, comment='類型: purchase/generation/refund/bonus/admin_adjust'),
        sa.Column('balance_before', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('balance_after', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('stripe_payment_intent_id', sa.String(length=255), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('reference_type', sa.String(length=50), nullable=True),
        sa.Column('reference_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )
    op.create_index('ix_credit_transactions_user_type', 'credit_transactions', ['user_id', 'transaction_type'])
    op.create_index('ix_credit_transactions_stripe', 'credit_transactions', ['stripe_payment_intent_id'])

    # Create pricing_plans table
    op.create_table('pricing_plans',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('plan_type', sa.String(length=50), nullable=False, server_default='one_time'),
        sa.Column('credits', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('price_cents', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('price_display', sa.String(length=20), nullable=False),
        sa.Column('currency', sa.String(length=3), nullable=False, server_default='usd'),
        sa.Column('stripe_price_id', sa.String(length=255), nullable=True),
        sa.Column('features', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('sort_order', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('badge', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )

    # Create revenue_splits table
    op.create_table('revenue_splits',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('transaction_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('credit_transactions.id', ondelete='SET NULL'), nullable=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('source_type', sa.String(length=50), nullable=False, comment='collaboration/co_creation/referral'),
        sa.Column('source_reference_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('total_amount_cents', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('platform_percentage', sa.Float(), nullable=False, server_default='30.0'),
        sa.Column('platform_amount_cents', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('participants', sa.JSON(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('settled_at', sa.String(length=30), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    )
    op.create_index('ix_revenue_splits_user_status', 'revenue_splits', ['user_id', 'status'])


def downgrade() -> None:
    op.drop_table('revenue_splits')
    op.drop_table('pricing_plans')
    op.drop_table('credit_transactions')
    op.drop_column('users', 'subscription_end')
    op.drop_column('users', 'subscription_plan')
    op.drop_column('users', 'stripe_customer_id')
    op.drop_column('users', 'total_credits_purchased')
    op.drop_column('users', 'credit_balance')
