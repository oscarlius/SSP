<template>
  <div class="stats-page">
    <div class="page-title">📊 统计报表</div>

    <!-- 总览卡片 -->
    <div class="overview-card card">
      <div class="overview-title">本月总览</div>
      <div class="overview-grid">
        <div class="overview-item">
          <div class="overview-value">{{ overview.month_use_count || 0 }}</div>
          <div class="overview-label">总使用次数</div>
        </div>
        <div class="overview-item">
          <div class="overview-value">{{ overview.active_users || 0 }}</div>
          <div class="overview-label">活跃用户</div>
        </div>
        <div class="overview-item">
          <div class="overview-value">{{ overview.in_use_count || 0 }}</div>
          <div class="overview-label">当前使用中</div>
        </div>
        <div class="overview-item">
          <div class="overview-value">{{ overview.queue_count || 0 }}</div>
          <div class="overview-label">当前排队</div>
        </div>
      </div>
    </div>

    <!-- 使用趋势 -->
    <div class="trend-card card">
      <div class="card-title">📈 使用趋势（近7天）</div>
      <div class="trend-chart">
        <div
          v-for="(item, index) in trendData"
          :key="index"
          class="trend-bar-wrapper"
        >
          <div class="trend-bar" :style="{ height: getBarHeight(item.count) + '%' }">
            <span class="bar-value">{{ item.count }}</span>
          </div>
          <span class="bar-label">{{ item.day }}</span>
        </div>
      </div>
    </div>

    <!-- 软件使用分布 -->
    <div class="distribution-card card">
      <div class="card-title">🔥 软件使用分布</div>
      <div class="distribution-list">
        <div
          v-for="item in softwareDistribution"
          :key="item.software_id"
          class="distribution-item"
        >
          <div class="distribution-header">
            <span class="software-name">{{ item.software_name }}</span>
            <span class="usage-rate">{{ item.rate }}%</span>
          </div>
          <a-progress
            :percent="item.rate"
            :stroke-width="8"
            :show-text="false"
            :status="getProgressStatus(item.rate)"
          />
          <div class="distribution-detail">
            <span>{{ item.count }}次</span>
            <span>{{ item.time }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 我的统计 -->
    <div class="my-stats-card card">
      <div class="card-title">👤 我的统计</div>
      <div class="my-stats-grid">
        <div class="my-stat-item">
          <div class="my-stat-value">{{ myStats.month?.use_count || 0 }}</div>
          <div class="my-stat-label">本月使用次数</div>
        </div>
        <div class="my-stat-item">
          <div class="my-stat-value">{{ formatTime(myStats.month?.total_time || 0) }}</div>
          <div class="my-stat-label">本月使用时长</div>
        </div>
        <div class="my-stat-item">
          <div class="my-stat-value">{{ myStats.total?.use_count || 0 }}</div>
          <div class="my-stat-label">累计使用次数</div>
        </div>
        <div class="my-stat-item">
          <div class="my-stat-value">{{ formatTime(myStats.total?.total_time || 0) }}</div>
          <div class="my-stat-label">累计使用时长</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'

const overview = ref({})
const myStats = ref({ month: {}, total: {} })
const trendData = ref([])
const softwareDistribution = ref([])

const fetchData = async () => {
  try {
    const [overviewRes, statsRes] = await Promise.all([
      api.getOverview(),
      api.getMyStats({ user_id: 1 })
    ])

    if (overviewRes.code === 0) {
      overview.value = overviewRes.data
    }
    if (statsRes.code === 0) {
      myStats.value = statsRes.data
    }

    // 模拟趋势数据
    trendData.value = generateTrendData()

    // 模拟软件分布数据
    softwareDistribution.value = [
      { software_id: 1, software_name: '设计软件A', count: 128, time: '128小时', rate: 85 },
      { software_id: 2, software_name: '办公软件B', count: 98, time: '98小时', rate: 72 },
      { software_id: 3, software_name: '协作软件C', count: 65, time: '65小时', rate: 58 }
    ]
  } catch (error) {
    console.error('Failed to fetch data:', error)
  }
}

const generateTrendData = () => {
  const days = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
  return days.map(day => ({
    day,
    count: Math.floor(Math.random() * 20) + 5
  }))
}

const getBarHeight = (count) => {
  const max = Math.max(...trendData.value.map(d => d.count))
  return (count / max) * 100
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

const getProgressStatus = (rate) => {
  if (rate >= 80) return 'success'
  if (rate >= 50) return 'normal'
  if (rate >= 30) return 'warning'
  return 'danger'
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.stats-page {
  padding-bottom: 20px;
}

.card-title {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 16px;
}

/* 总览卡片 */
.overview-card {
  background: linear-gradient(135deg, #3370ff 0%, #5c8dff 100%);
  color: #fff;
}

.overview-title {
  font-size: 14px;
  opacity: 0.9;
  margin-bottom: 16px;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.overview-item {
  text-align: center;
}

.overview-value {
  font-size: 24px;
  font-weight: 600;
}

.overview-label {
  font-size: 12px;
  opacity: 0.8;
  margin-top: 4px;
}

/* 趋势图表 */
.trend-chart {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  height: 160px;
  padding-top: 20px;
}

.trend-bar-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
}

.trend-bar {
  width: 24px;
  background: linear-gradient(180deg, #3370ff 0%, #5c8dff 100%);
  border-radius: 4px 4px 0 0;
  position: relative;
  min-height: 20px;
  transition: height 0.3s;
}

.bar-value {
  position: absolute;
  top: -20px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 12px;
  color: #3370ff;
}

.bar-label {
  font-size: 12px;
  color: #86909c;
  margin-top: 8px;
}

/* 软件分布 */
.distribution-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.distribution-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.usage-rate {
  font-size: 14px;
  font-weight: 500;
  color: #3370ff;
}

.distribution-detail {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #86909c;
  margin-top: 4px;
}

/* 我的统计 */
.my-stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.my-stat-item {
  text-align: center;
  padding: 12px;
  background: #f7f8fa;
  border-radius: 8px;
}

.my-stat-value {
  font-size: 20px;
  font-weight: 600;
  color: #1d2129;
}

.my-stat-label {
  font-size: 12px;
  color: #86909c;
  margin-top: 4px;
}
</style>
