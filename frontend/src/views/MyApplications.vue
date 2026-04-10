<template>
  <div class="my-applications-page">
    <div class="page-title">我的申请</div>

    <!-- 当前使用中 -->
    <div v-if="currentApplication" class="current-section">
      <div class="section-title">
        <icon-time theme="filled" size="18" fill="#ff7d00" />
        <span>当前使用</span>
      </div>

      <div class="current-card card">
        <div class="software-info">
          <span class="software-icon">{{ currentApplication.software?.icon || '📦' }}</span>
          <div>
            <div class="software-name">{{ currentApplication.software_name }}</div>
            <div class="account-phone">账号：{{ currentApplication.account?.phone }}</div>
          </div>
        </div>

        <div class="time-info">
          <div class="remaining-time">
            剩余时间：<span class="time-value">{{ formatTime(currentApplication.remaining_seconds) }}</span>
          </div>
        </div>

        <!-- 验证码区域 -->
        <div class="otp-section">
          <div class="otp-title">最新验证码</div>
          <div v-if="currentApplication.latest_otp" class="otp-display">
            <div class="otp-code">{{ currentApplication.latest_otp.code }}</div>
            <div class="otp-expire">
              有效期至：{{ formatExpireTime(currentApplication.latest_otp.expire_at) }}
            </div>
            <a-button type="text" size="small" @click="copyOtp(currentApplication.latest_otp.code)">
              <icon-copy theme="outline" size="16" />
              复制
            </a-button>
          </div>
          <div v-else class="otp-empty">
            <a-spin v-if="otpLoading" />
            <span v-else>暂无验证码，请先在软件端发送验证码</span>
          </div>
        </div>

        <!-- 使用说明 -->
        <div class="usage-guide">
          <div class="guide-title">使用说明：</div>
          <ol class="guide-list">
            <li>在软件登录页面输入手机号：{{ currentApplication.account?.full_phone }}</li>
            <li>点击获取验证码</li>
            <li>等待上方显示最新验证码</li>
            <li>输入验证码完成登录</li>
          </ol>
        </div>

        <div class="action-buttons">
          <a-button type="primary" status="danger" long @click="releaseAccount">
            使用完毕，释放账号
          </a-button>
        </div>
      </div>
    </div>

    <!-- 排队中 -->
    <div v-if="queueApplications.length > 0" class="queue-section">
      <div class="section-title">
        <icon-wait theme="filled" size="18" fill="#86909c" />
        <span>排队中</span>
      </div>

      <div
        v-for="app in queueApplications"
        :key="app.id"
        class="queue-card card"
      >
        <div class="queue-info">
          <span class="software-name">{{ app.software_name }}</span>
          <span class="queue-position">第 {{ app.queue_position }} 位</span>
        </div>
        <div class="queue-estimate">
          预计等待：约 {{ app.queue_position * 30 }} 分钟
        </div>
        <a-button type="text" status="danger" size="small" @click="cancelQueue(app.id)">
          取消排队
        </a-button>
      </div>
    </div>

    <!-- 历史记录 -->
    <div class="history-section">
      <div class="section-title">
        <icon-history theme="outline" size="18" />
        <span>历史记录</span>
      </div>

      <div v-if="historyLoading" class="loading">
        <a-spin />
      </div>

      <div v-else-if="historyApplications.length === 0" class="empty">
        <a-empty description="暂无历史记录" />
      </div>

      <div v-else class="history-list">
        <div
          v-for="app in historyApplications"
          :key="app.id"
          class="history-item"
        >
          <div class="history-left">
            <span class="history-time">{{ formatDate(app.created_at) }}</span>
            <span class="history-software">{{ app.software_name }}</span>
          </div>
          <div class="history-right">
            <span :class="['history-status', `status-${app.status}`]">
              {{ app.status_text }}
            </span>
            <span v-if="app.duration > 0" class="history-duration">
              {{ app.duration }}分钟
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { Message } from '@arco-design/web-vue'
import { IconTime, IconWait, IconHistory, IconCopy } from '@icon-park/vue-next'
import api from '@/api'
import dayjs from 'dayjs'

const currentApplication = ref(null)
const queueApplications = ref([])
const historyApplications = ref([])
const historyLoading = ref(false)
const otpLoading = ref(false)

let refreshTimer = null

const fetchData = async () => {
  try {
    // 获取当前使用中的申请
    const currentRes = await api.getCurrentApplication({ user_id: 1 })
    if (currentRes.code === 0 && currentRes.data) {
      currentApplication.value = currentRes.data
    } else {
      currentApplication.value = null
    }

    // 获取所有申请
    const allRes = await api.getMyApplications({ user_id: 1 })
    if (allRes.code === 0) {
      const apps = allRes.data || []
      queueApplications.value = apps.filter(a => a.status === 0)
      historyApplications.value = apps.filter(a => a.status === 2 || a.status === 3)
    }
  } catch (error) {
    console.error('Failed to fetch data:', error)
  }
}

const fetchOtp = async () => {
  if (!currentApplication.value?.account_id) return

  otpLoading.value = true
  try {
    const res = await api.getCurrentOtp({
      account_id: currentApplication.value.account_id,
      user_id: 1
    })
    if (res.code === 0 && res.data) {
      currentApplication.value.latest_otp = res.data
    }
  } catch (error) {
    console.error('Failed to fetch OTP:', error)
  } finally {
    otpLoading.value = false
  }
}

const formatTime = (seconds) => {
  if (!seconds || seconds <= 0) return '0分0秒'
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}分${secs}秒`
}

const formatExpireTime = (time) => {
  if (!time) return ''
  return dayjs(time).format('HH:mm:ss')
}

const formatDate = (time) => {
  if (!time) return ''
  return dayjs(time).format('MM-DD HH:mm')
}

const copyOtp = (code) => {
  navigator.clipboard.writeText(code)
  Message.success('验证码已复制')
}

const releaseAccount = async () => {
  if (!currentApplication.value) return

  try {
    const res = await api.cancelApplication({
      application_id: currentApplication.value.id,
      user_id: 1
    })
    if (res.code === 0) {
      Message.success('账号已释放')
      currentApplication.value = null
      fetchData()
    } else {
      Message.warning(res.message)
    }
  } catch (error) {
    Message.error('操作失败')
  }
}

const cancelQueue = async (applicationId) => {
  try {
    const res = await api.cancelApplication({
      application_id: applicationId,
      user_id: 1
    })
    if (res.code === 0) {
      Message.success('已取消排队')
      fetchData()
    } else {
      Message.warning(res.message)
    }
  } catch (error) {
    Message.error('操作失败')
  }
}

onMounted(() => {
  fetchData()
  // 每10秒刷新验证码
  refreshTimer = setInterval(() => {
    fetchOtp()
    fetchData()
  }, 10000)
})

onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
})
</script>

<style scoped>
.my-applications-page {
  padding-bottom: 20px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 500;
  color: #1d2129;
  margin-bottom: 12px;
}

/* 当前使用卡片 */
.current-card {
  border: 2px solid #ff7d00;
}

.software-info {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.software-info .software-icon {
  font-size: 32px;
}

.software-info .software-name {
  font-size: 16px;
  font-weight: 600;
}

.software-info .account-phone {
  font-size: 13px;
  color: #86909c;
}

.time-info {
  background: #fff7e8;
  border-radius: 8px;
  padding: 12px;
  margin-bottom: 16px;
}

.remaining-time {
  text-align: center;
  font-size: 14px;
}

.time-value {
  font-size: 20px;
  font-weight: 600;
  color: #ff7d00;
}

/* 验证码区域 */
.otp-section {
  background: #f7f8fa;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 16px;
  text-align: center;
}

.otp-title {
  font-size: 13px;
  color: #86909c;
  margin-bottom: 12px;
}

.otp-code {
  font-size: 36px;
  font-weight: 600;
  letter-spacing: 8px;
  color: #3370ff;
  margin-bottom: 8px;
}

.otp-expire {
  font-size: 12px;
  color: #86909c;
  margin-bottom: 8px;
}

.otp-empty {
  color: #86909c;
  font-size: 13px;
  padding: 20px 0;
}

/* 使用说明 */
.usage-guide {
  background: #f7f8fa;
  border-radius: 8px;
  padding: 12px;
  margin-bottom: 16px;
}

.guide-title {
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 8px;
}

.guide-list {
  font-size: 12px;
  color: #86909c;
  padding-left: 20px;
  margin: 0;
}

.guide-list li {
  margin-bottom: 4px;
}

/* 排队卡片 */
.queue-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.queue-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.queue-position {
  font-size: 12px;
  color: #ff7d00;
}

.queue-estimate {
  font-size: 12px;
  color: #86909c;
}

/* 历史记录 */
.history-list {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
}

.history-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid #f2f3f5;
}

.history-item:last-child {
  border-bottom: none;
}

.history-left {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.history-time {
  font-size: 12px;
  color: #86909c;
}

.history-software {
  font-size: 14px;
}

.history-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.history-status {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
}

.history-status.status-2 {
  background: #e8ffea;
  color: #00b42a;
}

.history-status.status-3 {
  background: #f2f3f5;
  color: #86909c;
}

.history-duration {
  font-size: 12px;
  color: #86909c;
}

.loading,
.empty {
  display: flex;
  justify-content: center;
  padding: 40px;
}
</style>
