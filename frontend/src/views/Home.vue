<template>
  <div class="home-page">
    <!-- 统计概览卡片 - 骨架屏 + 滚动计数 -->
    <div class="stats-row">
      <template v-if="statsLoading">
        <div v-for="i in 4" :key="i" class="stat-card lark-card stat-card--skeleton">
          <div class="skeleton" style="width:40px;height:40px;border-radius:10px;flex-shrink:0"></div>
          <div style="flex:1">
            <div class="skeleton" style="width:48px;height:24px;margin-bottom:6px;border-radius:4px"></div>
            <div class="skeleton" style="width:64px;height:14px;border-radius:4px"></div>
          </div>
        </div>
      </template>
      <template v-else>
        <div
          v-for="(stat, i) in statsCards"
          :key="stat.label"
          class="stat-card lark-card stagger-item"
        >
          <div class="stat-card__icon" :style="{ background: stat.bgColor }">
            <component :is="stat.icon" theme="filled" size="20" :fill="stat.iconColor" />
          </div>
          <div class="stat-card__body">
            <div class="stat-card__value">
              <AnimatedNumber :to="stat.numericValue" :suffix="stat.suffix" />
            </div>
            <div class="stat-card__label">{{ stat.label }}</div>
          </div>
        </div>
      </template>
    </div>

    <!-- 软件列表 -->
    <div class="section-header">
      <h2 class="lark-section-title">
        <Application theme="outline" size="18" fill="#3370FF" />
        可用软件
      </h2>
    </div>

    <!-- 骨架屏 -->
    <div v-if="loading" class="software-grid">
      <div v-for="i in 3" :key="i" class="software-card lark-card software-card--skeleton">
        <div class="software-card__header" style="margin-bottom:16px">
          <div class="skeleton" style="width:48px;height:48px;border-radius:12px;flex-shrink:0"></div>
          <div style="flex:1;padding-left:14px">
            <div class="skeleton" style="width:80px;height:16px;margin-bottom:8px;border-radius:4px"></div>
            <div class="skeleton" style="width:160px;height:13px;border-radius:4px"></div>
          </div>
        </div>
        <div class="skeleton" style="width:140px;height:13px;border-radius:4px;margin-bottom:16px"></div>
        <div style="display:flex;justify-content:space-between;align-items:center;padding-top:14px;border-top:1px solid #F0F1F2">
          <div class="skeleton" style="width:80px;height:12px;border-radius:4px"></div>
          <div class="skeleton" style="width:72px;height:28px;border-radius:7px"></div>
        </div>
      </div>
    </div>

    <div v-else-if="softwareList.length === 0" class="lark-empty">
      <a-empty description="暂无可用软件" />
    </div>

    <transition-group v-else name="card-list" tag="div" class="software-grid" appear>
      <div
        v-for="(software, i) in softwareList"
        :key="software.id"
        class="software-card lark-card"
        :class="{ 'software-card--active': hoveredId === software.id }"
        :style="{ animationDelay: `${i * 0.06}s` }"
        @mouseenter="hoveredId = software.id"
        @mouseleave="hoveredId = null"
        @click="goToDetail(software.id)"
      >
        <div class="software-card__header">
          <div class="software-card__icon-wrap" :class="{ 'icon-pulse': software.in_use_count > 0 }">
            <span class="software-card__emoji">{{ software.icon }}</span>
          </div>
          <div class="software-card__meta">
            <div class="software-card__name">{{ software.name }}</div>
            <div class="software-card__desc">{{ software.description }}</div>
          </div>
          <!-- availability heatmap indicator -->
          <div class="availability-ring" :style="availabilityStyle(software)"></div>
        </div>

        <div class="software-card__stats">
          <div class="account-indicator">
            <span class="account-indicator__item">
              <span class="lark-dot lark-dot--success"></span>
              <span>空闲 {{ software.idle_count }}</span>
            </span>
            <span class="account-indicator__item">
              <span class="lark-dot lark-dot--warning"></span>
              <span>使用中 {{ software.in_use_count }}</span>
            </span>
            <span v-if="software.queue_count > 0" class="account-indicator__item">
              <span class="lark-dot lark-dot--default"></span>
              <span>排队 {{ software.queue_count }}</span>
            </span>
          </div>

          <!-- availability progress bar -->
          <div class="avail-bar-track">
            <div
              class="avail-bar-fill"
              :style="{
                width: `${(software.idle_count / (software.account_count || 1)) * 100}%`,
                background: software.idle_count === 0 ? '#FF7D00' : '#00B42A'
              }"
            ></div>
          </div>
        </div>

        <div class="software-card__footer">
          <span class="software-card__account-count">共 {{ software.account_count }} 个账号</span>
          <a-button
            type="primary"
            size="small"
            class="apply-btn"
            @click.stop="goToDetail(software.id)"
          >
            <template #icon><RightSmall theme="outline" size="14" /></template>
            申请使用
          </a-button>
        </div>
      </div>
    </transition-group>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, defineComponent, h } from 'vue'
import { useRouter } from 'vue-router'
import {
  Application,
  Time,
  Peoples,
  Trophy,
  RightSmall,
  ChartHistogramOne
} from '@icon-park/vue-next'
import api from '@/api'

// ─── Animated Number Component ────────────────────────────────
const AnimatedNumber = defineComponent({
  props: {
    to: { type: [Number, String], default: 0 },
    suffix: { type: String, default: '' },
    duration: { type: Number, default: 800 }
  },
  setup(props) {
    const displayed = ref(0)
    const animate = () => {
      const target = parseFloat(props.to) || 0
      if (target === 0) { displayed.value = 0; return }
      const start = performance.now()
      const step = (now) => {
        const progress = Math.min((now - start) / props.duration, 1)
        const ease = 1 - Math.pow(1 - progress, 3) // easeOutCubic
        displayed.value = Math.round(ease * target)
        if (progress < 1) requestAnimationFrame(step)
      }
      requestAnimationFrame(step)
    }
    onMounted(animate)
    return () => h('span', { class: 'animated-number' },
      `${displayed.value}${props.suffix}`)
  }
})

const router = useRouter()
const loading = ref(true)
const statsLoading = ref(true)
const softwareList = ref([])
const overview = ref({})
const myStats = ref({})
const hoveredId = ref(null)

const statsCards = computed(() => [
  {
    label: '当前使用中',
    numericValue: overview.value.in_use_count || 0,
    suffix: '',
    icon: Time,
    bgColor: '#FFF7E8',
    iconColor: '#FF7D00'
  },
  {
    label: '排队等待',
    numericValue: overview.value.queue_count || 0,
    suffix: '',
    icon: Peoples,
    bgColor: '#F2F3F5',
    iconColor: '#86909C'
  },
  {
    label: '本月使用',
    numericValue: myStats.value.month?.use_count || 0,
    suffix: '次',
    icon: ChartHistogramOne,
    bgColor: '#EEF3FF',
    iconColor: '#3370FF'
  },
  {
    label: '我的排名',
    numericValue: myStats.value.rank || 0,
    suffix: '',
    icon: Trophy,
    bgColor: '#E8FFEA',
    iconColor: '#00B42A'
  }
])

const availabilityStyle = (sw) => {
  const rate = sw.account_count > 0 ? sw.idle_count / sw.account_count : 0
  const color = rate === 0 ? '#FF7D00' : rate < 0.5 ? '#FFA940' : '#00B42A'
  return {
    background: `conic-gradient(${color} ${rate * 360}deg, #F2F3F5 0deg)`
  }
}

const fetchData = async () => {
  try {
    const [softwareRes, overviewRes, statsRes] = await Promise.all([
      api.getSoftwareList(),
      api.getOverview(),
      api.getMyStats()
    ])

    if (softwareRes.code === 0) softwareList.value = softwareRes.data
    if (overviewRes.code === 0) overview.value = overviewRes.data
    if (statsRes.code === 0) myStats.value = statsRes.data

    statsLoading.value = false
    loading.value = false
  } catch (error) {
    console.error('Failed to fetch data:', error)
    statsLoading.value = false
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
  padding-bottom: 24px;
}

/* ── Stats Row ── */
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 24px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 18px;
  cursor: default;
  overflow: hidden;
}

.stat-card--skeleton {
  pointer-events: none;
}

.stat-card__icon {
  width: 42px;
  height: 42px;
  border-radius: 11px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: transform 0.2s ease;
}

.stat-card:hover .stat-card__icon {
  transform: scale(1.08) rotate(-3deg);
}

.stat-card__value {
  font-size: 24px;
  font-weight: 700;
  color: #1F2329;
  line-height: 30px;
  font-variant-numeric: tabular-nums;
}

.stat-card__label {
  font-size: 12px;
  color: #8F959E;
  line-height: 18px;
  margin-top: 2px;
}

/* ── Section header ── */
.section-header {
  margin-bottom: 14px;
}

/* ── Software Grid ── */
.software-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: 14px;
}

/* card-list transition */
.card-list-enter-active {
  transition: opacity 0.35s ease, transform 0.35s ease;
}
.card-list-enter-from {
  opacity: 0;
  transform: translateY(16px);
}

.software-card {
  cursor: pointer;
  display: flex;
  flex-direction: column;
  transition: all 0.22s ease;
  position: relative;
  overflow: hidden;
}

.software-card::after {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: 10px;
  border: 2px solid transparent;
  transition: border-color 0.22s ease;
  pointer-events: none;
}

.software-card--active::after {
  border-color: #3370FF;
}

.software-card--active {
  transform: translateY(-3px);
  box-shadow: 0 8px 24px rgba(51, 112, 255, 0.12);
}

/* Icon wrap */
.software-card__header {
  display: flex;
  gap: 14px;
  margin-bottom: 14px;
  align-items: flex-start;
}

.software-card__icon-wrap {
  width: 48px;
  height: 48px;
  background: #F5F6F7;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background 0.2s ease, transform 0.2s ease;
}

.software-card:hover .software-card__icon-wrap {
  background: #EEF3FF;
  transform: scale(1.05) rotate(-2deg);
}

.icon-pulse {
  animation: icon-heartbeat 2.5s ease infinite;
}

@keyframes icon-heartbeat {
  0%, 100% { box-shadow: 0 0 0 0 rgba(255, 125, 0, 0); }
  50% { box-shadow: 0 0 0 5px rgba(255, 125, 0, 0.15); }
}

.software-card__emoji {
  font-size: 28px;
  line-height: 1;
}

.software-card__meta {
  flex: 1;
  min-width: 0;
}

.software-card__name {
  font-size: 15px;
  font-weight: 600;
  color: #1F2329;
  margin-bottom: 4px;
}

.software-card__desc {
  font-size: 13px;
  color: #8F959E;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Availability donut ring */
.availability-ring {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  flex-shrink: 0;
  margin-top: 2px;
}

/* Account status bar */
.software-card__stats {
  margin-bottom: 14px;
}

.account-indicator {
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.account-indicator__item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: #646A73;
}

/* Availability bar */
.avail-bar-track {
  height: 3px;
  background: #F0F1F2;
  border-radius: 2px;
  overflow: hidden;
}

.avail-bar-fill {
  height: 100%;
  border-radius: 2px;
  transition: width 0.8s cubic-bezier(0.4, 0, 0.2, 1),
              background 0.4s ease;
}

/* Card footer */
.software-card__footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid #F0F1F2;
  margin-top: auto;
}

.software-card__account-count {
  font-size: 12px;
  color: #8F959E;
}

.apply-btn {
  transition: all 0.2s ease !important;
}

.software-card:hover .apply-btn {
  box-shadow: 0 3px 10px rgba(51, 112, 255, 0.3) !important;
}
</style>
