<template>
  <div class="pricing-page">
    <div class="pricing-header">
      <h1>選擇適合你的計劃</h1>
      <p class="subtitle">解鎖 AI 影視創作的無限可能</p>
    </div>

    <div class="pricing-grid">
      <div
        v-for="plan in plans"
        :key="plan.id"
        class="pricing-card"
        :class="{ 'is-featured': plan.badge === '最受歡迎' }"
      >
        <div class="card-badge" v-if="plan.badge === '最受歡迎'">最受歡迎</div>
        <div class="card-badge premium" v-if="plan.badge === '專業之選'">專業之選</div>

        <div class="card-header">
          <h3>{{ plan.name }}</h3>
          <p class="plan-desc">{{ getPlanDescription(plan) }}</p>
        </div>

        <div class="card-price">
          <span class="price">{{ plan.plan_type === 'subscription' ? plan.price_display : (plan.price_cents === 0 ? '免費' : plan.price_display) }}</span>
          <span class="period" v-if="plan.plan_type === 'subscription'">/月</span>
        </div>

        <div class="card-credits" v-if="plan.credits > 0">
          <span class="credits-count">{{ plan.credits.toLocaleString() }}</span>
          <span class="credits-label">信用點</span>
        </div>
        <div class="card-credits unlimited" v-if="plan.plan_type === 'subscription' && plan.credits === 0">
          <span class="credits-count">∞</span>
          <span class="credits-label">無限信用點</span>
        </div>

        <ul class="features">
          <li v-for="feature in plan.features" :key="feature">
            <span class="check">✓</span> {{ feature }}
          </li>
        </ul>

        <el-button
          type="primary"
          size="large"
          class="cta-button"
          :class="{ 'is-free': plan.price_cents === 0 }"
          :disabled="plan.price_cents === 0"
          @click="handleSelectPlan(plan)"
        >
          {{ plan.price_cents === 0 ? '當前計劃' : `選擇 ${plan.name}` }}
        </el-button>
      </div>
    </div>

    <!-- Cost Matrix -->
    <div class="cost-section">
      <h2>信用點消耗一覽</h2>
      <div class="cost-grid">
        <div class="cost-item" v-for="(cost, type) in costMatrix" :key="type">
          <div class="cost-type">{{ getTypeLabel(type) }}</div>
          <div class="cost-value">{{ cost }} <span>信用點</span></div>
        </div>
      </div>
    </div>

    <!-- TopUp Dialog -->
    <CreditBalanceNav ref="topUpRef" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useCreditStore } from '@/stores/credits'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'
import CreditBalanceNav from '@/components/common/CreditBalanceNav.vue'

const store = useCreditStore()
const authStore = useAuthStore()
const router = useRouter()
const plans = ref([])
const costMatrix = ref({})

const getPlanDescription = (plan) => {
  const desc = {
    'Free': '適合嚐鮮體驗',
    'Creator Pro': '適合內容創作者',
    'Studio': '適合專業工作室',
    'Extra Credits': '隨時補充信用點',
  }
  return desc[plan.name] || ''
}

const getTypeLabel = (type) => {
  const labels = {
    image: '圖片生成',
    video: '影片生成',
    audio: '音頻生成',
    export: '匯出渲染',
  }
  return labels[type] || type
}

const handleSelectPlan = async (plan) => {
  if (!authStore.isAuthenticated) {
    router.push('/login?redirect=' + encodeURIComponent('/pricing'))
    return
  }

  if (plan.price_cents === 0) return // Free plan, already active

  try {
    const result = await store.createCheckout({
      plan_name: plan.name,
      price_cents: plan.price_cents,
      credits: plan.credits,
      success_url: window.location.origin + '/dashboard?payment=success',
      cancel_url: window.location.origin + '/pricing',
    })

    if (result.session_url) {
      window.location.href = result.session_url
    } else {
      ElMessage.error('支付系統錯誤')
    }
  } catch (error) {
    const msg = error?.response?.data?.message || '創建支付失敗'
    if (msg.includes('Stripe')) {
      ElMessage.warning('支付系統配置中，暫未開放購買')
    } else {
      ElMessage.error(msg)
    }
  }
}

onMounted(async () => {
  try {
    plans.value = await store.fetchPlans()
  } catch (e) {
    console.error('Failed to load plans', e)
  }
  try {
    const costs = await store.fetchCosts()
    costMatrix.value = costs.matrix || {}
  } catch (e) {
    console.error('Failed to load costs', e)
  }
})
</script>

<style scoped>
.pricing-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.pricing-header {
  text-align: center;
  margin-bottom: 40px;
}

.pricing-header h1 {
  font-size: 32px;
  font-weight: 800;
  background: linear-gradient(135deg, #667eea, #764ba2);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.subtitle {
  color: #999;
  font-size: 16px;
  margin-top: 8px;
}

.pricing-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 24px;
  margin-bottom: 48px;
}

.pricing-card {
  position: relative;
  border: 2px solid #eee;
  border-radius: 16px;
  padding: 32px 24px;
  background: #fff;
  transition: all 0.3s;
  display: flex;
  flex-direction: column;
}

.pricing-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px rgba(0,0,0,0.1);
}

.pricing-card.is-featured {
  border-color: #667eea;
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.15);
}

.card-badge {
  position: absolute;
  top: -12px;
  left: 50%;
  transform: translateX(-50%);
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: #fff;
  font-size: 12px;
  font-weight: 600;
  padding: 4px 16px;
  border-radius: 20px;
  white-space: nowrap;
}

.card-badge.premium {
  background: linear-gradient(135deg, #f093fb, #f5576c);
}

.card-header h3 {
  font-size: 20px;
  font-weight: 700;
  margin: 0 0 4px;
}

.plan-desc {
  font-size: 13px;
  color: #999;
  margin: 0;
}

.card-price {
  margin: 16px 0 8px;
}

.price {
  font-size: 36px;
  font-weight: 800;
  color: #333;
}

.period {
  font-size: 14px;
  color: #999;
  font-weight: 500;
}

.card-credits {
  margin-bottom: 16px;
  padding: 8px 12px;
  background: rgba(102, 126, 234, 0.06);
  border-radius: 8px;
  display: inline-flex;
  align-items: baseline;
  gap: 4px;
}

.card-credits.unlimited {
  background: rgba(245, 87, 108, 0.06);
}

.credits-count {
  font-size: 24px;
  font-weight: 800;
  color: #667eea;
}

.unlimited .credits-count {
  color: #f5576c;
}

.credits-label {
  font-size: 12px;
  color: #999;
}

.features {
  list-style: none;
  padding: 0;
  margin: 0 0 24px;
  flex: 1;
}

.features li {
  padding: 6px 0;
  font-size: 14px;
  color: #555;
}

.check {
  color: #52c41a;
  font-weight: 700;
  margin-right: 6px;
}

.cta-button {
  width: 100%;
  font-weight: 600;
}

.cta-button.is-free {
  background: #f0f0f0;
  border-color: #ddd;
  color: #999;
  cursor: default;
}

.cost-section {
  text-align: center;
  margin-top: 32px;
}

.cost-section h2 {
  font-size: 24px;
  font-weight: 700;
  color: #333;
  margin-bottom: 20px;
}

.cost-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 12px;
  max-width: 800px;
  margin: 0 auto;
}

.cost-item {
  background: #f9f9f9;
  border-radius: 12px;
  padding: 16px;
  transition: all 0.2s;
}

.cost-item:hover {
  background: #f0f0ff;
  transform: translateY(-2px);
}

.cost-type {
  font-size: 13px;
  color: #999;
  margin-bottom: 4px;
}

.cost-value {
  font-size: 20px;
  font-weight: 700;
  color: #667eea;
}

.cost-value span {
  font-size: 12px;
  font-weight: 400;
  color: #999;
}
</style>