<template>
  <div class="stats-page">
    <!-- 总览指标 - with counter animation -->
    <div class="overview-row">
      <div
        v-for="(item, i) in overviewCards"
        :key="item.label"
        class="overview-card lark-card stagger-item"
        :style="{ animationDelay: `${i * 0.07}s` }"
      >
        <div class="overview-card__icon" :style="{ background: item.bg }">
          <component :is="item.icon" theme="filled" size="20" :fill="item.color" />
        </div>
        <div class="overview-card__body">
          <transition name="count-flip" mode="out-in">
            <div class="overview-card__value" :key="item.value">
              <AnimatedNumber :to="item.value" />
            </div>
          </transition>
          <div class="overview-card__label">{{ item.label }}</div>
        </div>
      </div>
    </div>

    <!-- 使用趋势 - animated bars -->
    <div class="lark-card trend-card stagger-item" style="animation-delay:0.3s">
      <div class="lark-card-title">
        <ChartLine theme="outline" size="18" fill="#3370FF" />
        使用趋势（近7天）
      </div>
      <div class="trend-chart">
        <div
          v-for="(item, i) in trendData"
          :key="item.day"
          class="trend-col"
          @mouseenter="hoveredDay = i"
          @mouseleave="hoveredDay = null"
        >
          <div class="trend-bar-wrap">
            <transition name="bar-tooltip">
              <div v-if="hoveredDay === i" class="trend-tooltip">{{ item.count }}次</div>
            </transition>
            <div
              class="trend-bar"
              :class="{ 'trend-bar--hovered': hoveredDay === i }"
              :style="{
                height: barMounted ? `${getBarHeight(item.count)}%` : '0%',
                transitionDelay: `${i * 0.06}s`
              }"
            ></div>
          </div>
          <span class="trend-label">{{ item.day }}</span>
        </div>
      </div>
    </div>

    <div class="two-col">
      <!-- 软件使用分布 -->
      <div class="lark-card distribution-card stagger-item" style="animation-delay:0.36s">
        <div class="lark-card-title">
          <ChartPie theme="outline" size="18" fill="#FF7D00" />
          软件使用分布
        </div>
        <div class="distribution-list">
          <div
            v-for="(item, i) in softwareDistribution"
            :key="item.software_id"
            class="distribution-item"
          >
            <div class="distribution-item__header">
              <div class="distribution-item__left">
                <span class="dist-emoji">{{ item.icon }}</span>
                <span class="distribution-item__name">{{ item.software_name }}</span>
              </div>
              <span class="distribution-item__rate" :style="{ color: getRateColor(item.rate) }">{{ item.rate }}%</span>
            </div>
            <div class="dist-bar-track">
              <div
                class="dist-bar-fill"
                :style="{
                  width: barMounted ? `${item.rate}%` : '0%',
                  background: getRateColor(item.rate),
                  transitionDelay: `${(i + 1) * 0.1}s`
                }"
              ></div>
            </div>
            <div class="distribution-item__detail">
              <span>{{ item.count }}次</span>
              <span>{{ item.time }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 我的统计 -->
      <div class="lark-card my-stats-card stagger-item" style="animation-delay:0.42s">
        <div class="lark-card-title">
          <User theme="outline" size="18" fill="#00B42A" />
          我的统计
        </div>
        <div class="my-stats-grid">
          <div
            v-for="(stat, i) in myStatsCards"
            :key="stat.label"
            class="my-stats-item"
            :class="`my-stats-item--${stat.theme}`"
          >
            <div class="my-stats-item__value">{{ stat.value }}</div>
            <div class="my-stats-item__label">{{ stat.label }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, defineComponent, h } from 'vue'
import { ChartLine, ChartPie, User, Time, Peoples, ChartHistogramOne } from '@icon-park/vue-next'
import api from '@/api'

const AnimatedNumber = defineComponent({
  props: { to: { type: Number, default: 0 } },
  setup(props) {
    const displayed = ref(0)
    onMounted(() => {
      if (!props.to) return
      const start = performance.now()
      const step = (now) => {
        const p = Math.min((now - start) / 900, 1)
        displayed.value = Math.round((1 - Math.pow(1 - p, 3)) * props.to)
        if (p < 1) requestAnimationFrame(step)
      }
      requestAnimationFrame(step)
    })
    return () => h('span', displayed.value)
  }
})

const overview = ref({})
const myStats = ref({ month: {}, total: {} })
const trendData = ref([])
const softwareDistribution = ref([])
const hoveredDay = ref(null)
const barMounted = ref(false)

const overviewCards = computed(() => [
  { label: '本月使用人次', value: overview.value.month_use_count || 0, icon: ChartHistogramOne, bg: '#EEF3FF', color: '#3370FF' },
  { label: '活跃用户',     value: overview.value.active_users || 0,   icon: Peoples,           bg: '#E8FFEA', color: '#00B42A' },
  { label: '当前使用中',   value: overview.value.in_use_count || 0,   icon: Time,              bg: '#FFF7E8', color: '#FF7D00' },
  { label: '当前排队',     value: overview.value.queue_count || 0,    icon: Peoples,           bg: '#F2F3F5', color: '#8F959E' },
])

const myStatsCards = computed(() => {
  const v = myStats.value
  return [
    { label: '本月次数', value: v.month?.use_count || 0, theme: 'blue' },
    { label: '本月时长', value: formatTime(v.month?.total_time || 0), theme: 'orange' },
    { label: '累计次数', value: v.total?.use_count || 0, theme: 'green' },
    { label: '累计时长', value: formatTime(v.total?.total_time || 0), theme: 'purple' },
  ]
})

const getRateColor = (rate) => {
  if (rate >= 80) return '#00B42A'
  if (rate >= 50) return '#3370FF'
  return '#FF7D00'
}

const getBarHeight = (count) => {
  const max = Math.max(...trendData.value.map(d => d.count), 1)
  return Math.max((count / max) * 100, 5)
}

const formatTime = (m) => {
  if (!m) return '0h'
  const h = Math.floor(m / 60)
  const min = m % 60
  return h > 0 ? (min ? `${h}h${min}m` : `${h}h`) : `${min}m`
}

const fetchData = async () => {
  try {
    const [overviewRes, statsRes] = await Promise.all([
      api.getOverview(),
      api.getMyStats()
    ])
    if (overviewRes.code === 0) overview.value = overviewRes.data
    if (statsRes.code === 0) myStats.value = statsRes.data
  } catch {}

  const days = ['周一','周二','周三','周四','周五','周六','周日']
  trendData.value = days.map(day => ({
    day, count: Math.floor(Math.random() * 20) + 5
  }))

  softwareDistribution.value = [
    { software_id: 1, software_name: '设计软件A', icon: '🎨', count: 128, time: '128h', rate: 85 },
    { software_id: 2, software_name: '办公软件B', icon: '📄', count: 98,  time: '98h',  rate: 72 },
    { software_id: 3, software_name: '协作软件C', icon: '📊', count: 65,  time: '65h',  rate: 58 },
  ]

  // Trigger bar animations after DOM renders
  await nextTick()
  requestAnimationFrame(() => { barMounted.value = true })
}

onMounted(fetchData)
</script>

<style scoped>
.stats-page { padding-bottom: 24px; }

/* Count flip */
.count-flip-enter-active { transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1); }
.count-flip-enter-from   { transform: translateY(-14px); opacity: 0; }

/* ── Overview Row ── */
.overview-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 22px;
}

.overview-card {
  display: flex; align-items: center; gap: 14px;
  padding: 16px 18px;
  transition: all 0.2s ease;
}

.overview-card:hover {
  transform: translateY(-2px);
}

.overview-card__icon {
  width: 42px; height: 42px; border-radius: 11px;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
  transition: transform 0.2s ease;
}

.overview-card:hover .overview-card__icon {
  transform: scale(1.1) rotate(-4deg);
}

.overview-card__value {
  font-size: 24px; font-weight: 700; color: #1F2329; line-height: 30px;
  font-variant-numeric: tabular-nums;
}

.overview-card__label {
  font-size: 12px; color: #8F959E; margin-top: 2px;
}

/* ── Trend Chart ── */
.trend-card { margin-bottom: 22px; }

.trend-chart {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  height: 160px;
  padding-top: 28px;
  gap: 6px;
}

.trend-col {
  display: flex; flex-direction: column; align-items: center;
  flex: 1; cursor: pointer;
}

.trend-bar-wrap {
  display: flex; flex-direction: column; align-items: center;
  flex: 1; width: 100%; justify-content: flex-end;
  position: relative;
}

.trend-tooltip {
  position: absolute;
  top: -28px;
  background: #1F2329;
  color: #fff;
  font-size: 11px;
  font-weight: 600;
  padding: 3px 7px;
  border-radius: 4px;
  white-space: nowrap;
  z-index: 10;
}

.trend-tooltip::after {
  content: '';
  position: absolute;
  top: 100%; left: 50%; transform: translateX(-50%);
  border: 4px solid transparent;
  border-top-color: #1F2329;
}

.bar-tooltip-enter-active { transition: opacity 0.15s ease, transform 0.15s ease; }
.bar-tooltip-leave-active { transition: opacity 0.1s ease; }
.bar-tooltip-enter-from   { opacity: 0; transform: translateY(4px); }
.bar-tooltip-leave-to     { opacity: 0; }

.trend-bar {
  width: 100%;
  max-width: 32px;
  background: linear-gradient(180deg, #3370FF 0%, #7BA7FF 100%);
  border-radius: 4px 4px 0 0;
  min-height: 3px;
  transition: height 0.7s cubic-bezier(0.4, 0, 0.2, 1),
              background 0.2s ease,
              max-width 0.2s ease;
}

.trend-bar--hovered {
  background: linear-gradient(180deg, #1A4FCC 0%, #3370FF 100%);
  max-width: 40px;
}

.trend-label {
  font-size: 12px; color: #8F959E; margin-top: 8px;
}

/* ── Two Col ── */
.two-col {
  display: grid; grid-template-columns: 1fr 1fr; gap: 16px;
}

/* ── Distribution ── */
.distribution-list { display: flex; flex-direction: column; gap: 20px; }

.distribution-item__header {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 7px;
}

.distribution-item__left {
  display: flex; align-items: center; gap: 8px;
}

.dist-emoji { font-size: 18px; }

.distribution-item__name { font-size: 14px; font-weight: 500; color: #1F2329; }

.distribution-item__rate {
  font-size: 14px; font-weight: 700; transition: color 0.3s ease;
}

.dist-bar-track {
  height: 8px; background: #F0F1F2; border-radius: 4px; overflow: hidden;
}

.dist-bar-fill {
  height: 100%; border-radius: 4px;
  transition: width 0.9s cubic-bezier(0.4, 0, 0.2, 1);
}

.distribution-item__detail {
  display: flex; justify-content: space-between;
  font-size: 12px; color: #8F959E; margin-top: 4px;
}

/* ── My Stats ── */
.my-stats-grid {
  display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px;
}

.my-stats-item {
  padding: 16px; border-radius: 10px; text-align: center;
  transition: transform 0.2s ease;
  cursor: default;
}

.my-stats-item:hover { transform: scale(1.02); }

.my-stats-item--blue   { background: linear-gradient(135deg, #EEF3FF 0%, #E0ECFF 100%); }
.my-stats-item--orange { background: linear-gradient(135deg, #FFF7E8 0%, #FFE9C0 100%); }
.my-stats-item--green  { background: linear-gradient(135deg, #E8FFEA 0%, #C8F5CF 100%); }
.my-stats-item--purple { background: linear-gradient(135deg, #F4F0FF 0%, #E8DFF9 100%); }

.my-stats-item__value {
  font-size: 22px; font-weight: 700; color: #1F2329;
}

.my-stats-item__label {
  font-size: 12px; color: #8F959E; margin-top: 4px;
}
</style>
