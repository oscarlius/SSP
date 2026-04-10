<template>
  <div class="software-detail-page">
    <a-page-header
      :title="software.name"
      :subtitle="software.description"
      @back="goBack"
    >
      <template #extra>
        <span class="software-icon-large">{{ software.icon }}</span>
      </template>
    </a-page-header>

    <!-- 账号列表 -->
    <div class="page-title">账号状态</div>

    <div v-if="loading" class="loading">
      <a-spin />
    </div>

    <div v-else class="account-list">
      <div
        v-for="account in accounts"
        :key="account.id"
        class="account-card card"
      >
        <div class="account-header">
          <div class="account-phone">
            <icon-phone theme="outline" size="18" />
            <span>{{ account.phone }}</span>
          </div>
          <span :class="['status-tag', getStatusClass(account.status)]">
            {{ account.status_text }}
          </span>
        </div>

        <div v-if="account.status === 1" class="account-info">
          <div class="info-item">
            <span class="label">使用者：</span>
            <span class="value">{{ account.current_user_name }}</span>
          </div>
          <div class="info-item">
            <span class="label">剩余时间：</span>
            <span class="value">{{ formatTime(account.remaining_seconds) }}</span>
          </div>
        </div>

        <div v-if="account.queue_count > 0" class="queue-info">
          <icon-people theme="outline" size="16" />
          <span>排队 {{ account.queue_count }} 人</span>
        </div>

        <div class="account-actions">
          <a-button
            v-if="account.status === 0"
            type="primary"
            long
            @click="showApplyModal(account)"
          >
            申请使用
          </a-button>
          <a-button
            v-else
            type="outline"
            long
            @click="showApplyModal(account)"
          >
            排队等待
          </a-button>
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
import { IconPhone, IconPeople } from '@icon-park/vue-next'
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

const getStatusClass = (status) => {
  const classes = ['status-idle', 'status-in-use', 'status-queue']
  return classes[status] || 'status-idle'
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
      reason: applyForm.value.reason,
      user_id: 1
    })

    if (res.code === 0) {
      Message.success(res.message)
      applyVisible.value = false

      if (res.data.status === 'allocated') {
        // 直接分配成功，跳转到我的申请
        router.push('/my')
      } else {
        // 加入排队，刷新数据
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
  // 每30秒刷新一次
  refreshTimer = setInterval(fetchData, 30000)
})

onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
})
</script>

<style scoped>
.software-detail-page {
  padding-bottom: 20px;
}

.software-icon-large {
  font-size: 48px;
}

.account-card {
  margin-bottom: 12px;
}

.account-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.account-phone {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 500;
}

.account-info {
  background: #f7f8fa;
  border-radius: 8px;
  padding: 12px;
  margin-bottom: 12px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.info-item:last-child {
  margin-bottom: 0;
}

.info-item .label {
  color: #86909c;
}

.info-item .value {
  font-weight: 500;
}

.queue-info {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #86909c;
  font-size: 13px;
  margin-bottom: 12px;
}

.account-actions {
  padding-top: 12px;
  border-top: 1px solid #f2f3f5;
}

.loading {
  display: flex;
  justify-content: center;
  padding: 40px;
}
</style>
