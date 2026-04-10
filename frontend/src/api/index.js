import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截器：注入 JWT Token
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('ssp_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => Promise.reject(error)
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    // 401 说明 Token 过期或无效
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('ssp_token')
      localStorage.removeItem('ssp_user')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export default {
  // ── 认证相关 ──────────────────────────────────
  getFeishuLoginUrl() {
    return api.get('/auth/feishu/login')
  },
  getCurrentUser() {
    return api.get('/auth/me')
  },
  logout() {
    localStorage.removeItem('ssp_token')
    localStorage.removeItem('ssp_user')
    return api.post('/auth/logout')
  },

  // ── 软件相关 ──────────────────────────────────
  getSoftwareList() {
    return api.get('/software/list')
  },
  getSoftwareDetail(id) {
    return api.get(`/software/${id}`)
  },
  getSoftwareAccounts(id) {
    return api.get(`/software/${id}/accounts`)
  },

  // ── 申请相关 ──────────────────────────────────
  applySoftware(data) {
    return api.post('/application/apply', data)
  },
  getMyApplications(params) {
    return api.get('/application/my', { params })
  },
  getCurrentApplication(params) {
    return api.get('/application/current', { params })
  },
  cancelApplication(data) {
    return api.post('/application/cancel', data)
  },

  // ── 口令相关 ──────────────────────────────────
  getCurrentOtp(params) {
    return api.get('/otp/current', { params })
  },
  getOtpHistory(accountId) {
    return api.get(`/otp/list/${accountId}`)
  },
  receiveSms(data) {
    return api.post('/otp/receive', data)
  },
  manualInputOtp(data) {
    return api.post('/otp/manual', data)
  },

  // ── 统计排行 ──────────────────────────────────
  getMyStats(params) {
    return api.get('/stats/my', { params })
  },
  getOverview() {
    return api.get('/stats/overview')
  },
  getUserRanking(params) {
    return api.get('/stats/ranking/users', { params })
  },
  getSoftwareRanking(params) {
    return api.get('/stats/ranking/software', { params })
  },
  getDailyStats(params) {
    return api.get('/stats/daily', { params })
  },

  // ── 管理后台 ──────────────────────────────────
  getSoftwareListAdmin() {
    return api.get('/admin/software')
  },
  createSoftware(data) {
    return api.post('/admin/software', data)
  },
  updateSoftware(id, data) {
    return api.put(`/admin/software/${id}`, data)
  },
  deleteSoftware(id) {
    return api.delete(`/admin/software/${id}`)
  },

  getAccounts(params) {
    return api.get('/admin/account', { params })
  },
  createAccount(data) {
    return api.post('/admin/account', data)
  },
  updateAccount(id, data) {
    return api.put(`/admin/account/${id}`, data)
  },
  deleteAccount(id) {
    return api.delete(`/admin/account/${id}`)
  },
  forceReleaseAccount(id) {
    return api.post(`/admin/account/${id}/release`)
  },

  getUsers() {
    return api.get('/admin/user')
  },
  createUser(data) {
    return api.post('/admin/user', data)
  },
  updateUser(id, data) {
    return api.put(`/admin/user/${id}`, data)
  },
  deleteUser(id) {
    return api.delete(`/admin/user/${id}`)
  },

  getApplications(params) {
    return api.get('/admin/application', { params })
  }
}
