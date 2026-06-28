import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { get, post } from '@/services/api'

export const useCreditStore = defineStore('credits', () => {
  const balance = ref(0)
  const totalPurchased = ref(0)
  const subscriptionPlan = ref(null)
  const subscriptionEnd = ref(null)
  const loading = ref(false)
  const history = ref([])
  const totalHistory = ref(0)

  // 获取余额
  const fetchBalance = async () => {
    try {
      const data = await get('/credits/balance')
      balance.value = data.balance
      totalPurchased.value = data.total_purchased
      subscriptionPlan.value = data.subscription_plan
      subscriptionEnd.value = data.subscription_end
      return data
    } catch (error) {
      console.error('获取信用点余额失败:', error)
      throw error
    }
  }

  // 获取交易历史
  const fetchHistory = async (params = {}) => {
    try {
      const data = await get('/credits/history', { params })
      history.value = data.transactions
      totalHistory.value = data.total
      return data
    } catch (error) {
      console.error('获取交易历史失败:', error)
      throw error
    }
  }

  // 创建 Stripe Checkout Session
  const createCheckout = async (payload) => {
    try {
      const data = await post('/payments/create-checkout', payload)
      return data
    } catch (error) {
      console.error('创建支付会话失败:', error)
      throw error
    }
  }

  // 获取定价计划
  const fetchPlans = async () => {
    try {
      const data = await get('/pricing/plans')
      return data
    } catch (error) {
      console.error('获取定价计划失败:', error)
      throw error
    }
  }

  // 获取成本矩阵
  const fetchCosts = async () => {
    try {
      const data = await get('/pricing/costs')
      return data
    } catch (error) {
      console.error('获取成本表失败:', error)
      throw error
    }
  }

  return {
    balance,
    totalPurchased,
    subscriptionPlan,
    subscriptionEnd,
    loading,
    history,
    totalHistory,
    fetchBalance,
    fetchHistory,
    createCheckout,
    fetchPlans,
    fetchCosts,
  }
})

export default useCreditStore