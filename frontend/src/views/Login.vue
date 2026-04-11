<template>
  <div class="login-container">
    <div class="login-bg">
      <div class="bg-gradient"></div>
      <div class="bg-dots"></div>
    </div>
    
    <div class="login-card lark-card">
      <div class="login-header">
        <div class="logo-icon">
          <ShieldAdd theme="filled" size="32" :fill="['#fff', '#3370FF']" />
        </div>
        <h1 class="login-title">SSP 软件共享平台</h1>
        <p class="login-subtitle">为高效团队提供统一的软件账号管理与共享方案</p>
      </div>

      <div class="login-features">
        <div class="feature-item">
          <div class="feature-icon"><CheckOne theme="outline" size="14" fill="#00B42A"/></div>
          <span>账号池自动调度</span>
        </div>
        <div class="feature-item">
          <div class="feature-icon"><CheckOne theme="outline" size="14" fill="#00B42A"/></div>
          <span>验证码实时同步</span>
        </div>
        <div class="feature-item">
          <div class="feature-icon"><CheckOne theme="outline" size="14" fill="#00B42A"/></div>
          <span>飞书身份统一认证</span>
        </div>
      </div>

      <div class="login-action">
        <a-button 
          type="primary" 
          long 
          size="large" 
          :loading="loading"
          class="feishu-login-btn"
          @click="handleFeishuLogin"
        >
          <template #icon><component :is="Home" v-if="false" /> <span class="feishu-icon-svg"></span></template>
          飞书账号登录
        </a-button>
        <p class="login-tip">系统将自动同步您的飞书姓名、头像及部门信息</p>
      </div>

      <div class="login-footer">
        © 2026 SSP Team · 内部系统
      </div>
    </div>

    <!-- 授权失败提示 -->
    <a-alert v-if="errorMsg" type="error" class="login-alert" closable @close="errorMsg = ''">
      {{ errorMsg }}
    </a-alert>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ShieldAdd, CheckOne } from '@icon-park/vue-next'
import api from '@/api'
import { Message } from '@arco-design/web-vue'

const route = useRoute()
const loading = ref(false)
const errorMsg = ref('')

const handleFeishuLogin = async () => {
  loading.value = true
  try {
    const res = await api.getFeishuLoginUrl()
    if (res.code === 0 && res.data.auth_url) {
      window.location.href = res.data.auth_url
    } else {
      Message.error('获取登录地址失败')
      loading.value = false
    }
  } catch (err) {
    const msg = err.response?.data?.message
    Message.error(msg || '与服务器通信失败')
    loading.value = false
  }
}

onMounted(() => {
  // 检查是否有错误信息返回
  const params = new URLSearchParams(window.location.search)
  const err = params.get('auth_error')
  if (err) {
    errorMsg.value = `登录失败: ${err === 'cancelled' ? '用户取消授权' : err}`
    // 清理 URL
    window.history.replaceState({}, document.title, window.location.pathname)
  }
})
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  background: #F5F6F7;
}

.login-bg {
  position: absolute;
  inset: 0;
  z-index: 0;
}

.bg-gradient {
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at 10% 20%, rgba(51, 112, 255, 0.05) 0%, transparent 40%),
              radial-gradient(circle at 90% 80%, rgba(51, 112, 255, 0.08) 0%, transparent 40%);
}

.bg-dots {
  position: absolute;
  inset: 0;
  background-image: radial-gradient(#3370FF 0.5px, transparent 0.5px);
  background-size: 24px 24px;
  opacity: 0.1;
}

.login-card {
  width: 400px;
  padding: 40px;
  z-index: 10;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.08);
  text-align: center;
  animation: card-appear 0.6s cubic-bezier(0.34, 1.56, 0.64, 1);
}

@keyframes card-appear {
  from { opacity: 0; transform: translateY(30px) scale(0.95); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

.login-header {
  margin-bottom: 32px;
}

.logo-icon {
  width: 64px;
  height: 64px;
  background: linear-gradient(135deg, #3370FF 0%, #2B5FD9 100%);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
  box-shadow: 0 4px 15px rgba(51, 112, 255, 0.3);
}

.login-title {
  font-size: 24px;
  font-weight: 700;
  color: #1F2329;
  letter-spacing: 1px;
}

.login-subtitle {
  font-size: 14px;
  color: #8F959E;
  margin-top: 8px;
  line-height: 22px;
}

.login-features {
  display: flex;
  flex-direction: column;
  gap: 12px;
  background: #F5F6F7;
  padding: 16px;
  border-radius: 12px;
  margin-bottom: 32px;
  text-align: left;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #646A73;
}

.feishu-login-btn {
  height: 48px !important;
  font-size: 16px !important;
  font-weight: 500 !important;
  background: #3370FF !important;
  border-radius: 8px !important;
  transition: all 0.3s ease !important;
}

.feishu-login-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(51, 112, 255, 0.45) !important;
}

.feishu-icon-svg {
  display: inline-block;
  width: 18px;
  height: 18px;
  background: url('data:image/svg+xml;utf8,<svg width="1024" height="1024" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg"><path d="M512 0C229.23 0 0 229.23 0 512s229.23 512 512 512 512-229.23 512-512S794.77 0 512 0zm0 942.08c-237.52 0-430.08-192.56-430.08-430.08S274.48 81.92 512 81.92s430.08 192.56 430.08 430.08-192.56 430.08-430.08 430.08z" fill="%23ffffff"/><path d="M720.5 448c-8.8 0-16 7.2-16 16v160.5c0 8.8 7.2 16 16 16s16-7.2 16-16V464c0-8.8-7.2-16-16-16zm-56 0c-8.8 0-16 7.2-16 16v160.5c0 8.8 7.2 16 16 16s16-7.2 16-16V464c0-8.8-7.2-16-16-16zm-56 0c-8.8 0-16 7.2-16 16v160.5c0 8.8 7.2 16 16 16s16-7.2 16-16V464c0-8.8-7.2-16-16-16z" fill="%23ffffff"/></svg>') center/contain no-repeat;
  margin-right: 8px;
  position: relative;
  top: 2px;
}

.login-tip {
  font-size: 12px;
  color: #8F959E;
  margin-top: 14px;
}

.login-footer {
  margin-top: 40px;
  font-size: 12px;
  color: #BBbfc4;
}

.login-alert {
  position: fixed;
  top: 24px;
  left: 50%;
  transform: translateX(-50%);
  width: 320px;
  z-index: 100;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}
</style>
