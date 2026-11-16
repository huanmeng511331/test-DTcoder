import axios from 'axios'

// 统一后端调用出口（系分 4.2.3：api 封装）；开发态经 Vite 代理 /api → :8000
const http = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

export function extractError(err) {
  const detail = err?.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map((item) => item.msg || '').filter(Boolean).join('；')
  return err?.message || '网络异常'
}

export function listHazards(params) {
  return http.get('/hazards', { params })
}

export function createHazard(data) {
  return http.post('/hazards', data)
}

export function getHazard(id) {
  return http.get(`/hazards/${id}`)
}

export function assignHazard(id, data) {
  return http.patch(`/hazards/${id}/assign`, data)
}

export function submitRectification(id, data) {
  return http.patch(`/hazards/${id}/rectification`, data)
}

export function acceptHazard(id, data) {
  return http.patch(`/hazards/${id}/acceptance`, data)
}

export function getStatistics() {
  return http.get('/hazards/statistics')
}

