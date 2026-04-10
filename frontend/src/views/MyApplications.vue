<template>
  <div class="my-page">
    <!-- ── 当前使用中 ── -->
    <transition name="section-slide" appear>
      <div v-if="currentApplication" class="current-section">
        <h2 class="lark-section-title">
          <Time theme="filled" size="18" fill="#FF7D00" />
          当前使用
        </h2>

        <div class="current-card lark-card">
          <div class="current-card__header">
            <div class="current-card__software">
              <div class="current-emoji-wrap">
                <span class="current-emoji">{{ currentApplication.software?.icon || '📦' }}</span>
                <span class="current-pulse"></span>
              </div>
              <div>
                <div class="current-card__name">{{ currentApplication.software_name }}</div>
                <div class="current-card__account">
                  <Phone theme="outline" size="13" fill="#8F959E" />
                  <span>{{ currentApplication.account?.phone }}</span>
                </div>
              </div>
            </div>
            <span class="lark-badge lark-badge--warning">
              <span class="lark-dot lark-dot--warning" style="animation: blink 1.5s step-start infinite;"></span>
              使用中
            </span>
          </div>

          <!-- 时间进度条 -->
          <div class="time-bar">
            <div class="time-bar__left">
              <Timer theme="outline" size="14" fill="#FF7D00" />
              <span class="time-bar__label">剩余时间</span>
            </div>
            <transition name="time-flip" mode="out-in">
              <span :key="currentApplication.remaining_seconds" class="time-bar__value">
                {{ formatTime(currentApplication.remaining_seconds) }}
              </span>
            </transition>
          </div>

          <!-- OTP 验证码区域 -->
          <div class="otp-wrapper">
            <div class="otp-header">
              <span class="otp-label">最新验证码</span>
              <transition name="fade-tag">
                <span v-if="currentApplication.latest_otp" class="otp-expire-tag lark-badge lark-badge--primary">
                  有效至 {{ formatExpireTime(currentApplication.latest_otp?.expire_at) }}
                </span>
              </transition>
            </div>

            <!-- 无 OTP 骨架 -->
            <div v-if="!currentApplication.latest_otp" class="otp-placeholder">
              <template v-if="otpLoading">
                <div v-for="i in 6" :key="i" class="otp-digit skeleton" style="height:56px"></div>
              </template>
              <div v-else class="otp-empty-msg">等待短信验证码...</div>
            </div>

            <!-- OTP 数字展示 -->
            <div v-else class="otp-code">
              <transition-group name="otp-digit-flip" tag="div" class="otp-digits-wrap">
                <div
                  v-for="(c, i) in otpDigits"
                  :key="`${otpKey}-${i}`"
                  class="otp-digit"
                  :style="{ animationDelay: `${i * 0.05}s` }"
                >
                  {{ c }}
                </div>
              </transition-group>
              <a-button
                type="outline"
                size="small"
                class="otp-copy-btn"
                @click="copyOtp(currentApplication.latest_otp.code)"
              >
                <template #icon><Copy theme="outline" size="14" /></template>
                复制
              </a-button>
            </div>
          </div>

          <!-- 使用说明 -->
          <div class="guide-steps">
            <div class="guide-steps__label">使用步骤</div>
            <div class="guide-steps__row">
              <div v-for="(step, i) in guideSteps" :key="i" class="guide-step">
                <div class="guide-step__num">{{ i + 1 }}</div>
                <div class="guide-step__text">{{ step }}</div>
              </div>
            </div>
          </div>

          <a-button type="primary" status="danger" long @click="releaseAccount">
            使用完毕，释放账号
          </a-button>
        </div>
      </div>
    </transition>

    <!-- ── 排队中 ── -->
    <transition name="section-slide" appear>
      <div v-if="queueApplications.length > 0" class="queue-section">
        <h2 class="lark-section-title">
          <Peoples theme="outline" size="18" fill="#8F959E" />
          排队等待
        </h2>

        <transition-group name="queue-item" tag="div" class="queue-list">
          <div v-for="app in queueApplications" :key="app.id" class="queue-card lark-card">
            <div class="queue-indicator">
              <div class="queue-indicator__num">{{ app.queue_position }}</div>
              <div class="queue-indicator__label">位</div>
            </div>
            <div class="queue-info">
              <div class="queue-name">{{ app.software_name }}</div>
              <div class="queue-estimate">预计等待约 {{ app.queue_position * 30 }} 分钟</div>
            </div>
            <a-button type="text" status="danger" size="small" @click="cancelQueue(app.id)">
              取消
            </a-button>
          </div>
        </transition-group>
      </div>
    </transition>

    <!-- ── 历史记录 ── -->
    <div class="history-section">
      <h2 class="lark-section-title">
        <History theme="outline" size="18" fill="#646A73" />
        历史记录
      </h2>

      <div v-if="historyLoading" class="lark-empty"><a-spin /></div>

      <div v-else-if="historyApplications.length === 0" class="lark-empty">
        <a-empty description="暂无历史记录" />
      </div>

      <div v-else class="history-table lark-card" style="padding:0;overflow:hidden">
        <table class="lark-table">
          <thead>
            <tr>
              <th>时间</th>
              <th>软件</th>
              <th>状态</th>
              <th>时长</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(app, i) in historyApplications"
              :key="app.id"
              class="history-row stagger-item"
              :style="{ animationDelay: `${i * 0.04}s` }"
            >
              <td class="cell-muted">{{ formatDate(app.created_at) }}</td>
              <td>{{ app.software_name }}</td>
              <td>
                <span :class="['lark-badge', app.status === 2 ? 'lark-badge--success' : 'lark-badge--default']">
                  {{ app.status_text }}
                </span>
              </td>
              <td class="cell-muted">{{ app.duration > 0 ? `${app.duration}分钟` : '-' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { Message } from '@arco-design/web-vue'
import { Time, Timer, History, Copy, Phone, Peoples, FileText } from '@icon-park/vue-next'
import api from '@/api'
import dayjs from 'dayjs'

const currentApplication = ref(null)
const queueApplications = ref([])
const historyApplications = ref([])
const historyLoading = ref(false)
const otpLoading = ref(false)
const otpKey = ref(0)

let refreshTimer = null

const guideSteps = ['输入手机号', '点击获取验证码', '复制上方验证码', '输入验证码登录']

const otpDigits = computed(() => {
  const code = currentApplication.value?.latest_otp?.code || ''
  return code.split('')
})

const fetchData = async () => {
  try {
    const currentRes = await api.getCurrentApplication()
    if (currentRes.code === 0 && currentRes.data) {
      currentApplication.value = currentRes.data
    } else {
      currentApplication.value = null
    }

    const allRes = await api.getMyApplications()
    if (allRes.code === 0) {
      const apps = allRes.data || []
      queueApplications.value = apps.filter(a => a.status === 0)
      historyApplications.value = apps.filter(a => a.status === 2 || a.status === 3)
    }
  } catch (error) {
    console.error('Failed:', error)
  }
}

const fetchOtp = async () => {
  if (!currentApplication.value?.account_id) return
  otpLoading.value = true
  try {
    const res = await api.getCurrentOtp({ account_id: currentApplication.value.account_id })
    if (res.code === 0 && res.data) {
      const prev = currentApplication.value?.latest_otp?.code
      currentApplication.value.latest_otp = res.data
      if (res.data.code !== prev) otpKey.value++
    }
  } catch {}
  finally { otpLoading.value = false }
}

const formatTime = (seconds) => {
  if (!seconds || seconds <= 0) return '0:00'
  const m = Math.floor(seconds / 60)
  const s = seconds % 60
  return `${m}:${String(s).padStart(2, '0')}`
}

const formatExpireTime = (time) => dayjs(time).format('HH:mm:ss')
const formatDate = (time) => dayjs(time).format('MM-DD HH:mm')

const copyOtp = (code) => {
  navigator.clipboard.writeText(code)
  Message.success('验证码已复制到剪贴板')
}

const releaseAccount = async () => {
  if (!currentApplication.value) return
  try {
    const res = await api.cancelApplication({ application_id: currentApplication.value.id, user_id: 1 })
    if (res.code === 0) {
      Message.success('账号已释放')
      currentApplication.value = null
      fetchData()
    } else {
      Message.warning(res.message)
    }
  } catch { Message.error('操作失败') }
}

const cancelQueue = async (id) => {
  try {
    const res = await api.cancelApplication({ application_id: id, user_id: 1 })
    if (res.code === 0) { Message.success('已取消排队'); fetchData() }
    else Message.warning(res.message)
  } catch { Message.error('操作失败') }
}

onMounted(() => {
  fetchData()
  refreshTimer = setInterval(() => { fetchOtp(); fetchData() }, 10000)
})

onUnmounted(() => clearInterval(refreshTimer))
</script>

<style scoped>
.my-page { padding-bottom: 24px; }

/* ── Section transitions ── */
.section-slide-enter-active {
  transition: opacity 0.4s ease, transform 0.4s ease;
}
.section-slide-enter-from {
  opacity: 0;
  transform: translateY(16px);
}

/* ── Sections ── */
.current-section, .queue-section, .history-section {
  margin-bottom: 24px;
}

/* ── Current card ── */
.current-card {
  border-left: 3px solid #FF7D00;
}

.current-card__header {
  display: flex; justify-content: space-between; align-items: flex-start;
  margin-bottom: 16px;
}

.current-card__software {
  display: flex; gap: 14px; align-items: center;
}

.current-emoji-wrap {
  width: 52px; height: 52px;
  background: #F5F6F7;
  border-radius: 14px;
  display: flex; align-items: center; justify-content: center;
  font-size: 30px;
  position: relative;
  flex-shrink: 0;
}

.current-pulse {
  position: absolute;
  inset: -3px;
  border-radius: 17px;
  border: 2px solid #FF7D00;
  opacity: 0;
  animation: pulse-ring 2s ease infinite;
}

@keyframes pulse-ring {
  0%   { transform: scale(1); opacity: 0.6; }
  100% { transform: scale(1.15); opacity: 0; }
}

.current-card__name {
  font-size: 16px; font-weight: 600; color: #1F2329;
}

.current-card__account {
  font-size: 13px; color: #8F959E;
  display: flex; align-items: center; gap: 4px; margin-top: 4px;
}

/* ── Time bar ── */
.time-bar {
  background: #FFF7E8; border-radius: 10px;
  padding: 12px 16px;
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 16px;
}

.time-bar__left {
  display: flex; align-items: center; gap: 6px;
  font-size: 13px; color: #646A73;
}

.time-bar__value {
  font-size: 24px; font-weight: 700; color: #FF7D00;
  font-variant-numeric: tabular-nums;
}

.time-flip-enter-active {
  transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.time-flip-enter-from {
  transform: translateY(-12px) scale(0.9);
  opacity: 0;
}

/* ── OTP ── */
.otp-wrapper {
  background: #F7F8FA;
  border-radius: 12px;
  padding: 18px 20px;
  margin-bottom: 16px;
}

.otp-header {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 14px;
}

.otp-label {
  font-size: 12px; font-weight: 600;
  color: #8F959E; letter-spacing: 1px; text-transform: uppercase;
}

.fade-tag-enter-active { transition: all 0.3s ease; }
.fade-tag-enter-from   { opacity: 0; transform: translateX(8px); }

.otp-code {
  display: flex; align-items: center; gap: 14px;
}

.otp-digits-wrap {
  display: flex; gap: 8px;
}

/* OTP digit flip transition */
.otp-digit-flip-enter-active {
  transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
  transition-delay: calc(var(--index, 0) * 50ms);
}
.otp-digit-flip-enter-from {
  transform: rotateX(90deg) translateY(-10px);
  opacity: 0;
}

.otp-digit {
  width: 42px; height: 56px;
  background: #FFFFFF;
  border: 1.5px solid #DEE0E3;
  border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 26px; font-weight: 800; color: #3370FF;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.06);
  animation: digit-drop 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) both;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.otp-digit:hover {
  border-color: #3370FF;
  box-shadow: 0 2px 10px rgba(51, 112, 255, 0.2);
}

@keyframes digit-drop {
  from { transform: translateY(-20px) scale(0.8); opacity: 0; }
  to   { transform: translateY(0) scale(1); opacity: 1; }
}

.otp-placeholder {
  display: flex; gap: 8px; align-items: center;
  min-height: 56px;
}

.otp-empty-msg {
  font-size: 14px; color: #8F959E;
  display: flex; align-items: center;
}

.otp-copy-btn {
  border-radius: 8px !important;
  transition: all 0.2s ease !important;
}
.otp-copy-btn:hover {
  box-shadow: 0 2px 8px rgba(51, 112, 255, 0.25) !important;
}

/* ── Guide steps ── */
.guide-steps {
  margin-bottom: 14px;
}

.guide-steps__label {
  font-size: 12px; font-weight: 500;
  color: #8F959E; margin-bottom: 8px;
}

.guide-steps__row {
  display: flex; gap: 6px;
}

.guide-step {
  flex: 1; display: flex; flex-direction: column;
  align-items: center; text-align: center; gap: 6px;
}

.guide-step__num {
  width: 22px; height: 22px; border-radius: 50%;
  background: #EEF3FF; color: #3370FF;
  font-size: 11px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
}

.guide-step__text {
  font-size: 11px; color: #646A73; line-height: 15px;
}

/* ── Queue ── */
.queue-list { display: flex; flex-direction: column; gap: 8px; }

.queue-item-enter-active { transition: all 0.3s ease; }
.queue-item-leave-active { transition: all 0.25s ease; }
.queue-item-enter-from   { opacity: 0; transform: translateX(-12px); }
.queue-item-leave-to     { opacity: 0; transform: translateX(12px); }

.queue-card {
  display: flex; align-items: center; gap: 14px;
  padding: 14px 16px; border-left: 3px solid #C9CDD4;
}

.queue-indicator {
  width: 40px; height: 40px; border-radius: 50%;
  background: #F5F6F7;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  flex-shrink: 0;
}

.queue-indicator__num {
  font-size: 16px; font-weight: 700; color: #1F2329; line-height: 1;
}

.queue-indicator__label {
  font-size: 10px; color: #8F959E;
}

.queue-info { flex: 1; }

.queue-name { font-size: 14px; font-weight: 500; color: #1F2329; }
.queue-estimate { font-size: 12px; color: #8F959E; margin-top: 2px; }

/* ── History table ── */
.lark-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.lark-table th {
  background: #F5F6F7; color: #8F959E; font-weight: 500;
  padding: 10px 16px; text-align: left;
  border-bottom: 1px solid #DEE0E3; font-size: 12px;
}
.lark-table td {
  padding: 12px 16px; border-bottom: 1px solid #F0F1F2; color: #1F2329;
}
.lark-table tr:last-child td { border-bottom: none; }
.lark-table tr:hover td { background: #F5F6F7; }

.history-row { animation: stagger-in 0.35s ease both; }
.cell-muted  { color: #8F959E; }

/* Blink dot */
@keyframes blink {
  0%, 100% { opacity: 1; }
  50%       { opacity: 0; }
}
</style>
