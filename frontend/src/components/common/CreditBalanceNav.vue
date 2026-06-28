<template>
  <div class="credit-balance-nav" @click="handleClick">
    <div class="credit-icon">✦</div>
    <div class="credit-info">
      <span class="credit-amount">{{ store.balance.toLocaleString() }}</span>
      <span class="credit-label">信用點</span>
    </div>
    <button class="topup-btn" @click.stop="showTopUp = true">+</button>

    <!-- 充值弹窗 -->
    <el-dialog v-model="showTopUp" title="購買信用點" :width="480" class="topup-dialog">
      <div class="plans-grid">
        <div
          v-for="plan in plans"
          :key="plan.id"
          class="plan-card"
          :class="{ 'is-selected': selectedPlan?.id === plan.id }"
          @click="selectedPlan = plan"
        >
          <div class="plan-badge" v-if="plan.badge">{{ plan.badge }}</div>
          <div class="plan-name">{{ plan.name }}</div>
          <div class="plan-credits">{{ plan.credits.toLocaleString() }}</div>
          <div class="plan-label">信用點</div>
          <div class="plan-price">{{ plan.price_display }}</div>
          <ul class="plan-features">
            <li v-for="feature in plan.features" :key="feature">{{ feature }}</li>
          </ul>
        </div>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showTopUp = false">取消</el-button>
          <el-button
            type="primary"
            :loading="purchasing"
            :disabled="!selectedPlan || selectedPlan.price_cents === 0"
            @click="handlePurchase"
          >
            {{ selectedPlan?.price_cents === 0 ? '免費' : `支付 ${selectedPlan?.price_display || ''}` }}
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useCreditStore } from '@/stores/credits'

const store = useCreditStore()
const showTopUp = ref(false)
const plans = ref([])
const selectedPlan = ref(null)
const purchasing = ref(false)

const handleClick = () => {
  store.fetchBalance()
}

const loadPlans = async () => {
  try {
    plans.value = await store.fetchPlans()
    if (plans.value.length > 0) {
      selectedPlan.value = plans.value[0]
    }
  } catch (e) {
    console.error('加载定价计划失败', e)
  }
}

const handlePurchase = async () => {
  if (!selectedPlan.value) return
  if (selectedPlan.value.price_cents === 0) return // Free plan

  purchasing.value = true
  try {
    const result = await store.createCheckout({
      plan_name: selectedPlan.value.name,
      price_cents: selectedPlan.value.price_cents,
      credits: selectedPlan.value.credits,
      success_url: window.location.origin + '/dashboard?payment=success',
      cancel_url: window.location.origin + '/pricing',
      stripe_price_id: selectedPlan.value.stripe_price_id || null,
    })

    // Redirect to Stripe Checkout
    if (result.session_url) {
      window.location.href = result.session_url
    } else {
      ElMessage.error('支付系统错误')
    }
  } catch (error) {
    const msg = error?.response?.data?.message || '创建支付失败'
    ElMessage.error(msg)
  } finally {
    purchasing.value = false
  }
}

onMounted(() => {
  store.fetchBalance().catch(() => {})
})
</script>

<style scoped>
.credit-balance-nav {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  cursor: pointer;
  transition: all 0.2s;
  user-select: none;
}

.credit-balance-nav:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.credit-icon {
  font-size: 14px;
  opacity: 0.9;
}

.credit-info {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}

.credit-amount {
  font-weight: 700;
  font-size: 14px;
}

.credit-label {
  font-size: 9px;
  opacity: 0.8;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.topup-btn {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  border: 1.5px solid rgba(255,255,255,0.6);
  background: transparent;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-left: 4px;
  transition: all 0.2s;
}

.topup-btn:hover {
  background: rgba(255,255,255,0.2);
  border-color: #fff;
}

.plans-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-top: 8px;
}

.plan-card {
  position: relative;
  border: 2px solid #e8e8e8;
  border-radius: 12px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.2s;
  text-align: center;
}

.plan-card:hover {
  border-color: #667eea;
}

.plan-card.is-selected {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.05);
}

.plan-badge {
  position: absolute;
  top: -10px;
  right: 8px;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: #fff;
  font-size: 10px;
  padding: 2px 8px;
  border-radius: 10px;
  font-weight: 600;
}

.plan-name {
  font-weight: 700;
  font-size: 14px;
  color: #333;
  margin-bottom: 4px;
}

.plan-credits {
  font-size: 28px;
  font-weight: 800;
  color: #667eea;
}

.plan-label {
  font-size: 11px;
  color: #999;
  margin-bottom: 4px;
}

.plan-price {
  font-size: 16px;
  font-weight: 700;
  color: #333;
  margin-bottom: 8px;
}

.plan-features {
  list-style: none;
  padding: 0;
  margin: 0;
  text-align: left;
  font-size: 11px;
  color: #666;
}

.plan-features li {
  padding: 2px 0;
}

.plan-features li::before {
  content: '✓ ';
  color: #52c41a;
  font-weight: 700;
}
</style>