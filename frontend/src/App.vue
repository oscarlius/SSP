<template>
  <a-config-provider>
    <div class="app-container">
      <!-- 顶部导航 -->
      <header class="app-header">
        <div class="header-left">
          <span class="logo">🔐 SSP</span>
          <span class="title">软件账号共享管理系统</span>
        </div>
        <div class="header-right">
          <a-avatar :style="{ backgroundColor: '#3370ff' }">
            <icon-user />
          </a-avatar>
          <span class="user-name">{{ userName }}</span>
        </div>
      </header>

      <!-- 主内容区 -->
      <main class="app-main">
        <router-view />
      </main>

      <!-- 底部导航 -->
      <nav class="app-nav">
        <router-link to="/" class="nav-item" :class="{ active: $route.path === '/' }">
          <icon-home />
          <span>首页</span>
        </router-link>
        <router-link to="/my" class="nav-item" :class="{ active: $route.path === '/my' }">
          <icon-file />
          <span>我的</span>
        </router-link>
        <router-link to="/ranking" class="nav-item" :class="{ active: $route.path === '/ranking' }">
          <icon-trophy />
          <span>排行榜</span>
        </router-link>
        <router-link to="/stats" class="nav-item" :class="{ active: $route.path === '/stats' }">
          <icon-bar-chart />
          <span>统计</span>
        </router-link>
        <router-link to="/admin" class="nav-item" :class="{ active: $route.path === '/admin' }">
          <icon-settings />
          <span>管理</span>
        </router-link>
      </nav>
    </div>
  </a-config-provider>
</template>

<script setup>
import { ref } from 'vue'
import {
  IconUser,
  IconHome,
  IconFile,
  IconTrophy,
  IconBarChart,
  IconSettings
} from '@icon-park/vue-next'

const userName = ref('测试用户')
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background-color: #f7f8fa;
  color: #1d2129;
  -webkit-font-smoothing: antialiased;
}

.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* 顶部导航 */
.app-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 56px;
  background: #fff;
  border-bottom: 1px solid #e5e6eb;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  z-index: 100;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo {
  font-size: 24px;
}

.title {
  font-size: 16px;
  font-weight: 600;
  color: #1d2129;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-name {
  font-size: 14px;
  color: #4e5969;
}

/* 主内容区 */
.app-main {
  flex: 1;
  padding: 72px 16px 80px;
  max-width: 800px;
  margin: 0 auto;
  width: 100%;
}

/* 底部导航 */
.app-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 60px;
  background: #fff;
  border-top: 1px solid #e5e6eb;
  display: flex;
  justify-content: space-around;
  align-items: center;
  z-index: 100;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  text-decoration: none;
  color: #86909c;
  font-size: 12px;
  padding: 8px 16px;
  transition: color 0.2s;
}

.nav-item svg {
  font-size: 24px;
}

.nav-item.active {
  color: #3370ff;
}

.nav-item:hover {
  color: #3370ff;
}

/* 卡片样式 */
.card {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 12px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

/* 页面标题 */
.page-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 16px;
  color: #1d2129;
}

/* 状态标签 */
.status-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.status-idle {
  background: #e8ffea;
  color: #00b42a;
}

.status-in-use {
  background: #fff7e8;
  color: #ff7d00;
}

.status-queue {
  background: #f2f3f5;
  color: #86909c;
}
</style>
