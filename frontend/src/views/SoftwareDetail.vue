<template>
  <div class="detail-page">
    <!-- 返回 + 标题 -->
    <div class="detail-header">
      <a-button type="text" class="back-btn" @click="goBack">
        <Left theme="outline" size="18" fill="#646A73" />
        <span>返回</span>
      </a-button>
    </div>

    <!-- 软件信息卡片 -->
    <div class="software-info-card lark-card">
      <div class="software-info__left">
        <div class="software-info__icon">
          <span>{{ software.icon || '📦' }}</span>
        </div>
        <div class="software-info__meta">
          <h1 class="software-info__name">{{ software.name }}</h1>
          <p class="software-info__desc">{{ software.description }}</p>
          <div class="software-info__tags">
            <span class="lark-badge lark-badge--primary">
              单次最长 {{ software.max_use_minutes || 30 }} 分钟
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- 账号列表 -->
    <div class="accounts-section">
      <h2 class="lark-section-title">
        <Phone theme="outline" size="18" fill="#3370FF" />
        账号状态
      </h2>

      <div v-if="loading" class="lark-empty">
        <a-spin />
      </div>

      <div v-else class="accounts-grid">
        <div
          v-for="account in accounts"
          :key="account.id"
          class="account-card lark-card"
          :class="{
            'account-card--idle': account.status === 0,
            'account-card--busy': account.status === 1
          }"
        >
          <div class="account-card__header">
            <div class="account-card__phone">
              <Phone theme="outline" size="16" fill="#646A73" />
              <span>{{ account.phone }}</span>
            </div>
            <span :class="['lark-badge', getStatusBadge(account.status)]">
              {{ account.status_text }}
            </span>
          </div>

          <div v-if="account.status === 1" class="account-card__usage">
            <div class="usage-row">
              <User theme="outline" size="14" fill="#8F959E" />
              <span class="usage-label">使用者</span>
              <span class="usage-value">{{ account.current_user_name }}</span>
            </div>
            <div class="usage-row">
              <Time theme="outline" size="14" fill="#8F959E" />
              <span class="usage-label">剩余</span>
              <span class="usage-value usage-value--highlight">{{ formatTime(account.remaining_seconds) }}</span>
            </div>
          </div>

          <div v-if="account.queue_count > 0" class="account-card__queue">
            <Peoples theme="outline" size="14" fill="#8F959E" />
            <span>排队 {{ account.queue_count }} 人</span>
          </div>

          <div class="account-card__action">
            <a-button
              v-if="account.status === 0"
              type="primary"
              long
              size="small"
              @click="showApplyModal(account)"
            >
              申请使用
            </a-button>
            <a-button
              v-else
              type="outline"
              long
              size="small"
              @click="showApplyModal(account)"
            >
              <Peoples theme="outline" size="14" />
              排队等待
            </a-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 申请弹窗 -->
    <a-modal
      v-model:visible="applyVisible"
      title="申请使用"
      @ok="submitApply"
      @cancel="applyVisible = false"
    >
      <a-form :model="applyForm" layout="vertical">
        <a-form-item label="申请原因">
          <a-textarea
            v-model="applyForm.reason"
            placeholder="请输入申请原因（可选）"
            :max-length="200"
            show-word-limit
          />
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Message } from '@arco-design/web-vue'
import { Phone, Left, Peoples, User, Time } from '@icon-park/vue-next'
import api from '@/api'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const software = ref({})
const accounts = ref([])
const applyVisible = ref(false)
const applyForm = ref({
  account_id: null,
  reason: ''
})

let refreshTimer = null

const fetchData = async () => {
  try {
    const res = await api.getSoftwareDetail(route.params.id)
    if (res.code === 0) {
      software.value = res.data
      accounts.value = res.data.accounts || []
    }
  } catch (error) {
    console.error('Failed to fetch data:', error)
  } finally {
    loading.value = false
  }
}

const getStatusBadge = (status) => {
  const map = ['lark-badge--success', 'lark-badge--warning', 'lark-badge--default']
  return map[status] || 'lark-badge--default'
}

const formatTime = (seconds) => {
  if (!seconds || seconds <= 0) return '0分0秒'
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}分${secs}秒`
}

const showApplyModal = (account) => {
  applyForm.value.account_id = account.id
  applyForm.value.reason = ''
  applyVisible.value = true
}

const submitApply = async () => {
  try {
    const res = await api.applySoftware({
      software_id: parseInt(route.params.id),
      account_id: applyForm.value.account_id,
      reason: applyForm.value.reason
    })

    if (res.code === 0) {
      Message.success(res.message)
      applyVisible.value = false

      if (res.data.status === 'allocated') {
        router.push('/my')
      } else {
        fetchData()
      }
    } else {
      Message.warning(res.message)
    }
  } catch (error) {
    Message.error('申请失败')
  }
}

const goBack = () => {
  router.push('/')
}

onMounted(() => {
  fetchData()
  refreshTimer = setInterval(fetchData, 30000)
})

onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
})
</script>

<style scoped>
.detail-page {
  padding-bottom: 24px;
}

.detail-header {
  margin-bottom: 16px;
}

.back-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: #646A73;
  font-size: 14px;
  padding: 4px 8px;
}

.back-btn:hover {
  color: #3370FF;
}

/* 软件信息卡片 */
.software-info-card {
  margin-bottom: 24px;
  padding: 24px;
}

.software-info__left {
  display: flex;
  gap: 20px;
  align-items: flex-start;
}

.software-info__icon {
  width: 64px;
  height: 64px;
  background: #F5F6F7;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36px;
  line-height: 1;
  flex-shrink: 0;
}

.software-info__name {
  font-size: 20px;
  font-weight: 700;
  color: #1F2329;
  margin-bottom: 6px;
}

.software-info__desc {
  font-size: 14px;
  color: #646A73;
  line-height: 22px;
  margin-bottom: 12px;
}

.software-info__tags {
  display: flex;
  gap: 8px;
}

/* 账号区 */
.accounts-section {
  margin-bottom: 24px;
}

.accounts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
}

.account-card {
  padding: 16px;
}

.account-card--idle {
  border-left: 3px solid #00B42A;
}

.account-card--busy {
  border-left: 3px solid #FF7D00;
}

.account-card__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.account-card__phone {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 15px;
  font-weight: 600;
  color: #1F2329;
}

.account-card__usage {
  background: #F5F6F7;
  border-radius: 6px;
  padding: 10px 12px;
  margin-bottom: 10px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.usage-row {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
}

.usage-label {
  color: #8F959E;
  min-width: 40px;
}

.usage-value {
  color: #1F2329;
  font-weight: 500;
}

.usage-value--highlight {
  color: #FF7D00;
}

.account-card__queue {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #8F959E;
  margin-bottom: 12px;
}

.account-card__action {
  padding-top: 12px;
  border-top: 1px solid #F0F1F2;
}
</style>
