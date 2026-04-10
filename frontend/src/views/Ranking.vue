<template>
  <div class="ranking-page">
    <div class="page-title">🏆 排行榜</div>

    <!-- 切换标签 -->
    <a-tabs v-model:active-key="activeTab" type="rounded">
      <a-tab-pane key="users" title="用户榜">
        <div v-if="userLoading" class="loading">
          <a-spin />
        </div>
        <div v-else class="ranking-list">
          <div
            v-for="(item, index) in userRanking"
            :key="item.id"
            class="ranking-item card"
            :class="{ 'is-me': item.user_id === 1 }"
          >
            <div class="rank-badge">
              <span v-if="index < 3" class="rank-icon">{{ item.rank_icon }}</span>
              <span v-else class="rank-number">{{ item.rank }}</span>
            </div>
            <a-avatar :style="{ backgroundColor: getAvatarColor(index) }">
              {{ item.user_name?.charAt(0) || '?' }}
            </a-avatar>
            <div class="user-info">
              <div class="user-name">{{ item.user_name }}</div>
              <div class="user-stats">
                <span>{{ item.use_count }}次</span>
                <span class="divider">|</span>
                <span>{{ formatTime(item.total_time) }}</span>
              </div>
            </div>
            <div v-if="item.user_id === 1" class="me-tag">我</div>
          </div>
        </div>
      </a-tab-pane>

      <a-tab-pane key="software" title="软件榜">
        <div v-if="softwareLoading" class="loading">
          <a-spin />
        </div>
        <div v-else class="ranking-list">
          <div
            v-for="(item, index) in softwareRanking"
            :key="item.id"
            class="ranking-item card"
          >
            <div class="rank-badge">
              <span v-if="index < 3" class="rank-icon">{{ item.rank_icon }}</span>
              <span v-else class="rank-number">{{ item.rank }}</span>
            </div>
            <div class="software-icon-wrapper">
              {{ getSoftwareIcon(item.software_id) }}
            </div>
            <div class="software-info">
              <div class="software-name">{{ item.software_name }}</div>
              <div class="software-stats">
                <span>{{ item.use_count }}人次</span>
                <span class="divider">|</span>
                <span>{{ formatTime(item.total_time) }}</span>
              </div>
            </div>
            <div class="usage-rate">
              <a-progress
                :percent="item.usage_rate"
                :stroke-width="6"
                :show-text="false"
                status="normal"
              />
              <span class="rate-text">{{ item.usage_rate }}%</span>
            </div>
          </div>
        </div>
      </a-tab-pane>
    </a-tabs>

    <!-- 我的排名 -->
    <div class="my-ranking card">
      <div class="my-ranking-title">我的排名</div>
      <div class="my-ranking-content">
        <div class="my-rank">
          <span class="rank-label">本月排名</span>
          <span class="rank-value">#{{ myRank }}</span>
        </div>
        <div class="my-stats">
          <div class="stat">
            <span class="stat-value">{{ myStats.month?.use_count || 0 }}</span>
            <span class="stat-label">本月使用次数</span>
          </div>
          <div class="stat">
            <span class="stat-value">{{ formatTime(myStats.month?.total_time || 0) }}</span>
            <span class="stat-label">本月使用时长</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import api from '@/api'

const activeTab = ref('users')
const userLoading = ref(false)
const softwareLoading = ref(false)
const userRanking = ref([])
const softwareRanking = ref([])
const myRank = ref(0)
const myStats = ref({ month: {} })

const softwareIcons = {
  1: '🎨',
  2: '📄',
  3: '📊'
}

const fetchUserRanking = async () => {
  userLoading.value = true
  try {
    const res = await api.getUserRanking({ limit: 20 })
    if (res.code === 0) {
      userRanking.value = res.data.list
    }
  } catch (error) {
    console.error('Failed to fetch user ranking:', error)
  } finally {
    userLoading.value = false
  }
}

const fetchSoftwareRanking = async () => {
  softwareLoading.value = true
  try {
    const res = await api.getSoftwareRanking({ limit: 10 })
    if (res.code === 0) {
      softwareRanking.value = res.data.list
    }
  } catch (error) {
    console.error('Failed to fetch software ranking:', error)
  } finally {
    softwareLoading.value = false
  }
}

const fetchMyStats = async () => {
  try {
    const res = await api.getMyStats({ user_id: 1 })
    if (res.code === 0) {
      myStats.value = res.data
      myRank.value = res.data.rank
    }
  } catch (error) {
    console.error('Failed to fetch my stats:', error)
  }
}

const formatTime = (minutes) => {
  if (!minutes) return '0小时'
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  if (hours > 0) {
    return mins > 0 ? `${hours}小时${mins}分` : `${hours}小时`
  }
  return `${mins}分钟`
}

const getAvatarColor = (index) => {
  const colors = ['#ff7d00', '#3370ff', '#00b42a', '#f53f3f', '#722ed1']
  return colors[index % colors.length]
}

const getSoftwareIcon = (id) => {
  return softwareIcons[id] || '📦'
}

watch(activeTab, (val) => {
  if (val === 'users' && userRanking.value.length === 0) {
    fetchUserRanking()
  } else if (val === 'software' && softwareRanking.value.length === 0) {
    fetchSoftwareRanking()
  }
})

onMounted(() => {
  fetchUserRanking()
  fetchMyStats()
})
</script>

<style scoped>
.ranking-page {
  padding-bottom: 20px;
}

.ranking-list {
  margin-top: 16px;
}

.ranking-item {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.ranking-item.is-me {
  background: #f2f7ff;
  border: 1px solid #3370ff;
}

.rank-badge {
  width: 32px;
  text-align: center;
}

.rank-icon {
  font-size: 24px;
}

.rank-number {
  font-size: 16px;
  font-weight: 600;
  color: #86909c;
}

.user-info,
.software-info {
  flex: 1;
}

.user-name,
.software-name {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 4px;
}

.user-stats,
.software-stats {
  font-size: 12px;
  color: #86909c;
}

.divider {
  margin: 0 8px;
}

.me-tag {
  background: #3370ff;
  color: #fff;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
}

.software-icon-wrapper {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f7f8fa;
  border-radius: 8px;
  font-size: 24px;
}

.usage-rate {
  width: 80px;
  text-align: right;
}

.rate-text {
  font-size: 12px;
  color: #86909c;
}

/* 我的排名 */
.my-ranking {
  margin-top: 20px;
}

.my-ranking-title {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 16px;
}

.my-ranking-content {
  display: flex;
  align-items: center;
  gap: 24px;
}

.my-rank {
  text-align: center;
}

.rank-label {
  display: block;
  font-size: 12px;
  color: #86909c;
  margin-bottom: 4px;
}

.rank-value {
  font-size: 28px;
  font-weight: 600;
  color: #3370ff;
}

.my-stats {
  flex: 1;
  display: flex;
  gap: 24px;
}

.stat {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 18px;
  font-weight: 600;
  color: #1d2129;
}

.stat-label {
  display: block;
  font-size: 12px;
  color: #86909c;
  margin-top: 4px;
}

.loading {
  display: flex;
  justify-content: center;
  padding: 40px;
}
</style>
