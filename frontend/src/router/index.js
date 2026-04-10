import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { public: true }
  },
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue')
  },
  {
    path: '/software/:id',
    name: 'SoftwareDetail',
    component: () => import('@/views/SoftwareDetail.vue')
  },
  {
    path: '/my',
    name: 'MyApplications',
    component: () => import('@/views/MyApplications.vue')
  },
  {
    path: '/ranking',
    name: 'Ranking',
    component: () => import('@/views/Ranking.vue')
  },
  {
    path: '/stats',
    name: 'Stats',
    component: () => import('@/views/Stats.vue')
  },
  {
    path: '/admin',
    name: 'Admin',
    component: () => import('@/views/Admin.vue'),
    meta: { admin: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 全局路由守卫
router.beforeEach((to, from, next) => {
  // 1. 处理从后端回调带回来的 token
  const urlParams = new URLSearchParams(window.location.search)
  const token = urlParams.get('token')
  
  if (token) {
    localStorage.setItem('ssp_token', token)
    // 清除 URL 中的 token 保持地址栏整洁
    const cleanUrl = window.location.origin + window.location.pathname
    window.history.replaceState({}, document.title, cleanUrl)
  }

  const isAuthenticated = !!localStorage.getItem('ssp_token')

  // 2. 检查权限
  if (to.meta.public) {
    // 公开页面
    if (isAuthenticated && to.name === 'Login') {
      next({ name: 'Home' })
    } else {
      next()
    }
  } else {
    // 需要登录的页面
    if (!isAuthenticated) {
      next({ name: 'Login' })
    } else {
      // TODO: 这里可以进一步检查 admin 权限
      next()
    }
  }
})

export default router
