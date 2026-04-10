<template>
  <a-config-provider>
    <!-- 全局 Loading 状态 -->
    <div v-if="globalLoading" class="global-loading">
      <a-spin dot size="32" />
    </div>

    <!-- 登录页不需要布局 -->
    <template v-else-if="route.name === 'Login'">
      <router-view />
    </template>

    <div v-else class="app-layout">
      <!-- 左侧边栏 -->
      <aside class="sidebar">
        <div class="sidebar-logo">
          <div class="logo-icon">
            <ShieldAdd theme="filled" size="22" :fill="['#fff', '#3370FF']" />
          </div>
          <span class="logo-text">SSP</span>
        </div>

        <nav class="sidebar-nav">
          <!-- 活动背景指示条，跟随导航项移动 -->
          <div
            class="nav-indicator"
            :style="indicatorStyle"
          ></div>

          <router-link
            v-for="(item, index) in navItems"
            :key="item.path"
            :to="item.path"
            class="nav-link"
            :class="{ active: isActive(item.path) }"
            :ref="el => { if (el) navRefs[index] = el }"
            @click="setActiveIndex(index)"
          >
            <component
              :is="item.icon"
              :theme="isActive(item.path) ? 'filled' : 'outline'"
              size="18"
              :fill="isActive(item.path) ? '#3370FF' : '#646A73'"
              class="nav-icon"
            />
            <span class="nav-label">{{ item.label }}</span>
            <transition name="badge-pop">
              <span v-if="item.badge" class="nav-badge">{{ item.badge }}</span>
            </transition>
          </router-link>
        </nav>

        <!-- 用户信息 -->
        <a-dropdown trigger="click" position="tr">
          <div class="sidebar-footer">
            <a-avatar :size="32" :style="{ background: 'linear-gradient(135deg, #3370FF 0%, #5c8dff 100%)', fontSize: '13px' }">
              <img v-if="user?.avatar_url" :src="user.avatar_url" alt="avatar" />
              <template v-else>{{ user?.name?.charAt(0) || 'U' }}</template>
            </a-avatar>
            <div class="user-meta">
              <div class="user-name">{{ user?.name || '未登录' }}</div>
              <div class="user-dept">{{ user?.department || '部门未知' }} · 在线</div>
            </div>
            <div class="user-status-dot"></div>
          </div>
          <template #content>
            <a-doption @click="handleLogout">
              <template #icon><LogoutIcon theme="outline" size="16"/></template>
              退出登录
            </a-doption>
          </template>
        </a-dropdown>
      </aside>

      <!-- 主内容区 -->
      <main class="main-content">
        <!-- 顶部栏 -->
        <header class="topbar">
          <transition name="title-slide" mode="out-in">
            <div class="topbar-title" :key="currentPageTitle">{{ currentPageTitle }}</div>
          </transition>
          <div class="topbar-actions">
            <a-input-search
              placeholder="搜索软件..."
              style="width: 240px"
              size="small"
              class="topbar-search"
            />
          </div>
        </header>

        <!-- 页面内容 - Router Transition -->
        <div class="page-content">
          <router-view v-slot="{ Component, route: currentRoute }">
            <transition name="page-fade" mode="out-in">
              <component :is="Component" :key="currentRoute.path" />
            </transition>
          </router-view>
        </div>
      </main>
    </div>
  </a-config-provider>
</template>

<script setup>
import { ref, computed, watch, nextTick, onMounted, provide } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Home,
  FileText,
  Trophy,
  ChartHistogram,
  SettingTwo,
  ShieldAdd,
  Logout as LogoutIcon
} from '@icon-park/vue-next'
import api from '@/api'
import { Message } from '@arco-design/web-vue'

const route = useRoute()
const router = useRouter()
const user = ref(null)
const globalLoading = ref(true)

// 提供用户信息给子组件
provide('currentUser', user)

const navRefs = ref([])
const indicatorTop = ref(0)
const indicatorVisible = ref(false)

const navItems = computed(() => {
  const items = [
    { path: '/', label: '工作台', icon: Home },
    { path: '/my', label: '我的申请', icon: FileText },
    { path: '/ranking', label: '排行榜', icon: Trophy },
    { path: '/stats', label: '数据看板', icon: ChartHistogram },
  ]
  // 管理员可见管理后台
  if (user.value?.role === 1) {
    items.push({ path: '/admin', label: '管理后台', icon: SettingTwo })
  }
  return items
})

const isActive = (path) => {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}

const currentPageTitle = computed(() => {
  const item = navItems.value.find(n => isActive(n.path))
  return item?.label || 'SSP 软件共享平台'
})

const activeIndex = computed(() => navItems.value.findIndex(n => isActive(n.path)))

const indicatorStyle = computed(() => ({
  top: `${indicatorTop.value}px`,
  opacity: indicatorVisible.value ? 1 : 0,
}))

const updateIndicator = async () => {
  await nextTick()
  const idx = activeIndex.value
  if (idx >= 0 && navRefs.value[idx]) {
    const el = navRefs.value[idx].$el || navRefs.value[idx]
    indicatorTop.value = el.offsetTop
    indicatorVisible.value = true
  }
}

const setActiveIndex = (index) => {
  // will auto-update via watch
}

const handleLogout = async () => {
  try {
    await api.logout()
    Message.success('已安全退出')
    router.push('/login')
  } catch (err) {
    router.push('/login')
  }
}

const fetchUserInfo = async () => {
  const token = localStorage.getItem('ssp_token')
  if (!token) {
    globalLoading.value = false
    return
  }
  
  try {
    const res = await api.getCurrentUser()
    if (res.code === 0) {
      user.value = res.data
      localStorage.setItem('ssp_user', JSON.stringify(res.data))
    }
  } catch (err) {
    console.error('Fetch user failed:', err)
  } finally {
    globalLoading.value = false
  }
}

watch(() => route.path, () => {
  updateIndicator()
}, { immediate: true })

onMounted(() => {
  fetchUserInfo()
})
</script>

<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  background-color: #F5F6F7;
  color: #1F2329;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  font-size: 14px;
  line-height: 22px;
}

.global-loading {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* ============================================================
   PAGE TRANSITIONS
   ============================================================ */
/* ... (unchanged styles) ... */
.page-fade-enter-active {
  transition: opacity 0.22s ease, transform 0.22s ease;
}
.page-fade-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
}
.page-fade-enter-from {
  opacity: 0;
  transform: translateY(8px);
}
.page-fade-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

/* Title slide */
.title-slide-enter-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.title-slide-leave-active {
  transition: opacity 0.15s ease, transform 0.15s ease;
}
.title-slide-enter-from {
  opacity: 0;
  transform: translateX(10px);
}
.title-slide-leave-to {
  opacity: 0;
  transform: translateX(-10px);
}

/* Badge pop */
.badge-pop-enter-active {
  transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.badge-pop-leave-active {
  transition: all 0.15s ease;
}
.badge-pop-enter-from {
  transform: scale(0);
  opacity: 0;
}
.badge-pop-leave-to {
  transform: scale(0);
  opacity: 0;
}

/* ============================================================
   LAYOUT
   ============================================================ */
.app-layout {
  display: flex;
  min-height: 100vh;
}

/* ============================================================
   SIDEBAR
   ============================================================ */
.sidebar {
  width: 220px;
  background: #FFFFFF;
  border-right: 1px solid #E8E9EB;
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  z-index: 100;
}

.sidebar-logo {
  height: 56px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  gap: 10px;
  border-bottom: 1px solid #F0F1F2;
}

.logo-icon {
  width: 32px;
  height: 32px;
  background: linear-gradient(135deg, #3370FF 0%, #2B5FD9 100%);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(51, 112, 255, 0.35);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.logo-icon:hover {
  transform: rotate(-5deg) scale(1.06);
  box-shadow: 0 4px 12px rgba(51, 112, 255, 0.45);
}

.logo-text {
  font-size: 17px;
  font-weight: 800;
  color: #1F2329;
  letter-spacing: 1.5px;
}

.sidebar-nav {
  flex: 1;
  padding: 10px 8px;
  display: flex;
  flex-direction: column;
  gap: 1px;
  position: relative;
}

/* Floating background indicator that transitions between nav items */
.nav-indicator {
  position: absolute;
  left: 8px;
  right: 8px;
  height: 36px;
  background: #EEF3FF;
  border-radius: 8px;
  transition: top 0.28s cubic-bezier(0.4, 0, 0.2, 1),
              opacity 0.2s ease;
  z-index: 0;
  pointer-events: none;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 8px 12px;
  border-radius: 8px;
  text-decoration: none;
  color: #646A73;
  font-size: 14px;
  font-weight: 400;
  transition: color 0.18s ease, background 0.18s ease;
  cursor: pointer;
  position: relative;
  z-index: 1;
  user-select: none;
}

.nav-link:hover {
  color: #1F2329;
  background: transparent;
}

.nav-link.active {
  color: #3370FF;
  font-weight: 500;
  background: transparent;
}

.nav-icon {
  transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  flex-shrink: 0;
}

.nav-link:hover .nav-icon {
  transform: scale(1.12);
}

.nav-link.active .nav-icon {
  transform: scale(1.08);
}

.nav-label {
  white-space: nowrap;
  flex: 1;
}

.nav-badge {
  background: #F53F3F;
  color: #fff;
  font-size: 11px;
  font-weight: 600;
  padding: 0 5px;
  border-radius: 8px;
  min-width: 16px;
  text-align: center;
  line-height: 16px;
}

/* Sidebar Footer */
.sidebar-footer {
  padding: 14px 16px;
  border-top: 1px solid #F0F1F2;
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  transition: background 0.15s ease;
}

.sidebar-footer:hover {
  background: #F5F6F7;
}

.user-meta {
  flex: 1;
  overflow: hidden;
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: #1F2329;
  line-height: 20px;
}

.user-dept {
  font-size: 11px;
  color: #8F959E;
  line-height: 18px;
}

.user-status-dot {
  width: 8px;
  height: 8px;
  background: #00B42A;
  border-radius: 50%;
  border: 2px solid #fff;
  box-shadow: 0 0 0 1px #00B42A;
  animation: pulse-status 2.5s ease infinite;
}

@keyframes pulse-status {
  0%, 100% { box-shadow: 0 0 0 1px #00B42A, 0 0 0 3px rgba(0, 180, 42, 0); }
  50% { box-shadow: 0 0 0 1px #00B42A, 0 0 0 4px rgba(0, 180, 42, 0.2); }
}

/* ============================================================
   MAIN CONTENT
   ============================================================ */
.main-content {
  flex: 1;
  margin-left: 220px;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.topbar {
  height: 56px;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid #E8E9EB;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  position: sticky;
  top: 0;
  z-index: 50;
}

.topbar-title {
  font-size: 16px;
  font-weight: 600;
  color: #1F2329;
}

.topbar-search {
  transition: width 0.3s ease;
}

.topbar-search:focus-within {
  width: 300px !important;
}

.page-content {
  flex: 1;
  padding: 24px;
  max-width: 1200px;
  width: 100%;
}

/* ============================================================
   DESIGN SYSTEM TOKENS (Global)
   ============================================================ */
.lark-card {
  background: #FFFFFF;
  border-radius: 10px;
  border: 1px solid #E8E9EB;
  padding: 20px;
  transition: box-shadow 0.2s ease, border-color 0.2s ease, transform 0.2s ease;
}

.lark-card:hover {
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.07);
  border-color: #D0D3D8;
}

.lark-card-title {
  font-size: 15px;
  font-weight: 600;
  color: #1F2329;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.lark-section-title {
  font-size: 14px;
  font-weight: 600;
  color: #1F2329;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 6px;
}

/* Status badges */
.lark-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 1px 8px;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 500;
  line-height: 20px;
}
.lark-badge--success { background: #E8FFEA; color: #00B42A; }
.lark-badge--warning { background: #FFF7E8; color: #FF7D00; }
.lark-badge--default { background: #F2F3F5; color: #86909C; }
.lark-badge--primary { background: #EEF3FF; color: #3370FF; }
.lark-badge--danger  { background: #FFECE8; color: #F53F3F; }

/* Dots */
.lark-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  display: inline-block;
}
.lark-dot--success { background: #00B42A; }
.lark-dot--warning { background: #FF7D00; }
.lark-dot--default { background: #C9CDD4; }
.lark-dot--primary { background: #3370FF; }

/* Empty state */
.lark-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 0;
  color: #8F959E;
  font-size: 14px;
}

/* ============================================================
   SKELETON LOADER
   ============================================================ */
@keyframes shimmer {
  0% { background-position: -600px 0; }
  100% { background-position: 600px 0; }
}

.skeleton {
  background: linear-gradient(90deg, #f0f0f0 25%, #e8e8e8 50%, #f0f0f0 75%);
  background-size: 600px 100%;
  animation: shimmer 1.5s infinite linear;
  border-radius: 6px;
}

/* ============================================================
   ARCO OVERRIDES
   ============================================================ */
.arco-btn {
  border-radius: 7px !important;
  transition: all 0.18s ease !important;
}

.arco-btn:active {
  transform: scale(0.97) !important;
}

.arco-btn-primary:not(:disabled):hover {
  box-shadow: 0 3px 10px rgba(51, 112, 255, 0.35) !important;
}

.arco-tabs-nav-type-rounded .arco-tabs-nav-tab-list .arco-tabs-tab {
  border-radius: 6px !important;
  transition: all 0.18s ease !important;
}

.arco-input-wrapper {
  border-radius: 7px !important;
}

.arco-modal {
  border-radius: 12px !important;
  overflow: hidden;
}

/* Scrollbar */
::-webkit-scrollbar {
  width: 5px;
  height: 5px;
}
::-webkit-scrollbar-thumb {
  background: #C9CDD4;
  border-radius: 4px;
}
::-webkit-scrollbar-track {
  background: transparent;
}

/* ============================================================
   GLOBAL ANIMATION UTILITIES
   ============================================================ */
/* ... (unchanged) ... */
</style>
