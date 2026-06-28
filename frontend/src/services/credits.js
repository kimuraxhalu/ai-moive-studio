import { get, post } from './api'

export const creditService = {
  // 获取余额
  getBalance() {
    return get('/credits/balance')
  },

  // 获取交易历史
  getHistory(params) {
    return get('/credits/history', { params })
  },

  // 估算成本
  estimateCost(generationType, count) {
    return get('/credits/estimate', {
      params: { generation_type: generationType, count }
    })
  },

  // 创建 Stripe Checkout
  createCheckout(data) {
    return post('/payments/create-checkout', data)
  },

  // 获取定价计划
  getPricingPlans() {
    return get('/pricing/plans')
  },

  // 获取成本表
  getCostMatrix() {
    return get('/pricing/costs')
  },

  // 计算生成成本
  calculateCost(data) {
    return post('/pricing/estimate', data)
  },

  // 分账计算
  calculateSplit(data) {
    return post('/split/calculate', data)
  },

  // 获取分账记录
  getSplitRecords(params) {
    return get('/split/records', { params })
  },
}

export default creditService