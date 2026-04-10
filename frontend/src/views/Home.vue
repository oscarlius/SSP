<template>
  <div class="home-page">
    <!-- 今日统计 -->
    <div class="stats-card card">
      <div class="stats-title">📊 今日统计</div>
      <div class="stats-grid">
        <div class="stat-item">
          <div class="stat-value">{{ overview.in_use_count || 0 }}</div>
          <div class="stat-label">使用中</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ overview.queue_count || 0 }}</div>
          <div class="stat-label">排队中</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ myStats.month?.use_count || 0 }}次</div>
          <div class="stat-label">本月使用</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">#{{ myStats.rank || '-' }}</div>
          <div class="stat-label">我的排名</div>
        </div>
      </div>
    </div>

    <!-- 软件列表 -->
    <div class="page-title">可用软件</div>

    <div v-if="loading" class="loading">
      <a-spin />
    </div>

    <div v-else-if="softwareList.length === 0" class="empty">
      <a-empty description="暂无可用软件" />
    </div>

    <div v-else class="software-list">
      <div
        v-for="software in softwareList"
        :key="software.id"
        class="software-card card"
        @click="goToDetail(software.id)"
      >
        <div class="software-header">
          <span class="software-icon">{{ software.icon }}</span>
          <div class="software-info">
            <div class="software-name">{{ software.name }}</div>
            <div class="software-desc">{{ software.description }}</div>
          </div>
        </div>
        <div class="software-footer">
          <div class="account-status">
            <span class="status-item">
              <span class="dot idle"></span>
              空闲 {{ software.idle_count }}
            </span>
            <span class="status-item">
              <span class="dot in-use"></span>
              使用中 {{ software.in_use_count }}
            </span>
            <span v-if="software.queue_count > 0" class="status-item">
              <span class="dot queue"></span>
              排队 {{ software.queue_count }}
            </span>
          </div>
          <a-button type="primary" size="small" @click.stop="goToDetail(software.id)">
            申请使用
          </a-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'

const router = useRouter()
const loading = ref(true)
const softwareList = ref([])
const overview = ref({})
const myStats = ref({})

const fetchData = async () => {
  loading.value = true
  try {
    const [softwareRes, overviewRes, statsRes] = await Promise.all([
      api.getSoftwareList(),
      api.getOverview(),
      api.getMyStats({ user_id: 1 })
    ])

    if (softwareRes.code === 0) {
      softwareList.value = softwareRes.data
    }
    if (overviewRes.code === 0) {
      overview.value = overviewRes.data
    }
    if (statsRes.code === 0) {
      myStats.value = statsRes.data
    }
  } catch (error) {
    console.error('Failed to fetch data:', error)
  } finally {
    loading.value = false
  }
}

const goToDetail = (id) => {
  router.push(`/software/${id}`)
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.home-page {
  padding-bottom: 20px;
}

/* 统计卡片 */
.stats-card {
  background: linear-gradient(135deg, #3370ff 0%, #5c8dff 100%);
  color: #fff;
}

.stats-title {
  font-size: 14px;
  margin-bottom: 16px;
  opacity: 0.9;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
}

.stat-label {
  font-size: 12px;
  opacity: 0.8;
  margin-top: 4px;
}

/* 软件卡片 */
.software-card {
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.software-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.software-header {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.software-icon {
  font-size: 40px;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f7f8fa;
  border-radius: 12px;
}

.software-info {
  flex: 1;
}

.software-name {
  font-size: 16px;
  font-weight: 600;
  color: #1d2129;
  margin-bottom: 4px;
}

.software-desc {
  font-size: 13px;
  color: #86909c;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.software-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid #f2f3f5;
}

.account-status {
  display: flex;
  gap: 12px;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #86909c;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.dot.idle {
  background: #00b42a;
}

.dot.in-use {
  background: #ff7d00;
}

.dot.queue {
  background: #86909c;
}

.loading,
.empty {
  display: flex;
  justify-content: center;
  padding: 40px;
}
</style>
