<template>
  <div class="ranking-page">
    <a-tabs v-model:active-key="activeTab" type="rounded" @change="onTabChange">
      <!-- ── 用户排行 ── -->
      <a-tab-pane key="users" title="用户排行">
        <div v-if="userLoading">
          <!-- Podium skeleton -->
          <div class="podium">
            <div v-for="i in 3" :key="i" class="podium-item" style="gap:8px">
              <div class="skeleton" :style="{ width: `${[48,56,44][i-1]}px`, height:`${[48,56,44][i-1]}px`, borderRadius:'50%' }"></div>
              <div class="skeleton" style="width:40px;height:12px;border-radius:4px"></div>
              <div class="skeleton" style="width:28px;height:12px;border-radius:4px"></div>
            </div>
          </div>
          <div class="lark-card" style="padding:0;overflow:hidden;">
            <div v-for="i in 5" :key="i" style="display:flex;align-items:center;gap:16px;padding:14px 16px;border-bottom:1px solid #F0F1F2">
              <div class="skeleton" style="width:24px;height:16px;border-radius:4px"></div>
              <div class="skeleton" style="width:28px;height:28px;border-radius:50%"></div>
              <div class="skeleton" style="flex:1;height:14px;border-radius:4px"></div>
              <div class="skeleton" style="width:48px;height:14px;border-radius:4px"></div>
            </div>
          </div>
        </div>

        <div v-else>
          <!-- Podium (前三名) -->
          <div v-if="userRanking.length >= 3" class="podium stagger-item">
            <div
              v-for="(item, i) in podiumOrder"
              :key="item.user_id"
              class="podium-item"
              :class="`podium-item--${['second','first','third'][i]}`"
            >
              <div class="podium-avatar" :class="`podium-avatar--${['second','first','third'][i]}`">
                <a-avatar
                  :size="[48, 60, 40][i]"
                  :style="{ background: podiumColors[i], fontSize: '16px' }"
                >{{ item.user_name?.charAt(0) }}</a-avatar>
                <span class="podium-crown">{{ ['🥈','🥇','🥉'][i] }}</span>
              </div>
              <div class="podium-name">{{ item.user_name }}</div>
              <div class="podium-count">{{ item.use_count }}次</div>
              <div class="podium-base" :class="`podium-base--${['second','first','third'][i]}`">
                <span class="podium-base__num">{{ ['2','1','3'][i] }}</span>
              </div>
            </div>
          </div>

          <!-- 排行榜表格 -->
          <transition-group name="rank-list" tag="div" class="lark-card" style="padding:0;overflow:hidden;" appear>
            <div
              v-for="(item, index) in userRanking"
              :key="item.user_id"
              class="rank-row"
              :class="{ 'rank-row--me': item.user_id === 1 }"
              :style="{ animationDelay: `${index * 0.04}s` }"
            >
              <div class="rank-row__rank">
                <span v-if="index < 3" class="rank-medal">{{ ['🥇','🥈','🥉'][index] }}</span>
                <span v-else class="rank-number">{{ item.rank }}</span>
              </div>
              <a-avatar :size="30" :style="{ background: getAvatarColor(index), fontSize: '13px' }">
                {{ item.user_name?.charAt(0) }}
              </a-avatar>
              <div class="rank-row__name">
                {{ item.user_name }}
                <span v-if="item.user_id === 1" class="lark-badge lark-badge--primary" style="margin-left:6px">我</span>
              </div>
              <div class="rank-row__bar">
                <div
                  class="rank-bar-fill"
                  :style="{
                    width: `${(item.use_count / (userRanking[0]?.use_count || 1)) * 100}%`,
                    background: index === 0 ? '#FF7D00' : index === 1 ? '#3370FF' : index === 2 ? '#00B42A' : '#C9CDD4'
                  }"
                ></div>
              </div>
              <div class="rank-row__count"><strong>{{ item.use_count }}</strong>次</div>
              <div class="rank-row__time">{{ formatTime(item.total_time) }}</div>
            </div>
          </transition-group>
        </div>
      </a-tab-pane>

      <!-- ── 软件热度 ── -->
      <a-tab-pane key="software" title="软件热度">
        <div v-if="softwareLoading" class="lark-empty"><a-spin /></div>
        <transition-group v-else name="rank-list" tag="div" class="software-ranking-list" appear>
          <div
            v-for="(item, index) in softwareRanking"
            :key="item.software_id"
            class="software-rank-card lark-card"
            :style="{ animationDelay: `${index * 0.06}s` }"
          >
            <div class="software-rank__medal">
              <span v-if="index < 3">{{ ['🥇','🥈','🥉'][index] }}</span>
              <span v-else class="rank-number">{{ index + 1 }}</span>
            </div>
            <div class="software-rank__icon">{{ getSoftwareIcon(item.software_id) }}</div>
            <div class="software-rank__meta">
              <div class="software-rank__name">{{ item.software_name }}</div>
              <div class="software-rank__bar-row">
                <div class="rank-bar-track">
                  <div
                    class="rank-bar-fill rank-bar-fill--animated"
                    :style="{
                      width: `${item.usage_rate || 80}%`,
                      background: index === 0 ? '#FF7D00' : '#3370FF'
                    }"
                  ></div>
                </div>
                <span class="rank-bar__pct">{{ item.usage_rate || 80 }}%</span>
              </div>
            </div>
            <div class="software-rank__stats">
              <div class="sw-stat">{{ item.use_count }}次</div>
              <div class="sw-stat sw-stat--muted">{{ formatTime(item.total_time) }}</div>
            </div>
          </div>
        </transition-group>
      </a-tab-pane>
    </a-tabs>

    <!-- 我的排名卡片 -->
    <div class="my-ranking lark-card stagger-item" style="animation-delay:0.3s">
      <div class="my-ranking__header lark-card-title">
        <RankingList theme="outline" size="18" fill="#3370FF" />
        我的本月排名
      </div>
      <div class="my-ranking__body">
        <div class="my-rank-display">
          <div class="my-rank-num">
            <transition name="number-switch" mode="out-in">
              <span :key="myRank">#{{ myRank || '-' }}</span>
            </transition>
          </div>
          <div class="my-rank-label">排名</div>
        </div>
        <div class="my-ranking__stats">
          <div class="my-stat">
            <div class="my-stat__val">
              <AnimatedNumber :to="myStats.month?.use_count || 0" />
            </div>
            <div class="my-stat__label">本月使用次数</div>
          </div>
          <div class="my-stat">
            <div class="my-stat__val">{{ formatTime(myStats.month?.total_time || 0) }}</div>
            <div class="my-stat__label">本月使用时长</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, defineComponent, h } from 'vue'
import { RankingList } from '@icon-park/vue-next'
import api from '@/api'

// Animated number
const AnimatedNumber = defineComponent({
  props: { to: { type: Number, default: 0 } },
  setup(props) {
    const displayed = ref(0)
    onMounted(() => {
      if (!props.to) return
      const start = performance.now()
      const step = (now) => {
        const p = Math.min((now - start) / 700, 1)
        const ease = 1 - Math.pow(1 - p, 3)
        displayed.value = Math.round(ease * props.to)
        if (p < 1) requestAnimationFrame(step)
      }
      requestAnimationFrame(step)
    })
    return () => h('span', displayed.value)
  }
})

const activeTab = ref('users')
const userLoading = ref(true)
const softwareLoading = ref(false)
const userRanking = ref([])
const softwareRanking = ref([])
const myRank = ref(0)
const myStats = ref({ month: {} })

const softwareIcons = { 1: '🎨', 2: '📄', 3: '📊' }
const podiumColors = ['#3370FF', '#FF7D00', '#00B42A']

const podiumOrder = computed(() => {
  if (userRanking.value.length < 3) return []
  return [userRanking.value[1], userRanking.value[0], userRanking.value[2]]
})

const fetchUserRanking = async () => {
  userLoading.value = true
  try {
    const res = await api.getUserRanking({ limit: 20 })
    if (res.code === 0) userRanking.value = res.data.list
  } catch {}
  finally { userLoading.value = false }
}

const fetchSoftwareRanking = async () => {
  softwareLoading.value = true
  try {
    const res = await api.getSoftwareRanking({ limit: 10 })
    if (res.code === 0) softwareRanking.value = res.data.list
  } catch {}
  finally { softwareLoading.value = false }
}

const fetchMyStats = async () => {
  try {
    const res = await api.getMyStats()
    if (res.code === 0) {
      myStats.value = res.data
      myRank.value = res.data.rank
    }
  } catch {}
}

const onTabChange = (key) => {
  if (key === 'software' && softwareRanking.value.length === 0) fetchSoftwareRanking()
}

const formatTime = (minutes) => {
  if (!minutes) return '0小时'
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  return h > 0 ? (m > 0 ? `${h}h${m}m` : `${h}h`) : `${m}m`
}

const getAvatarColor = (i) => {
  return ['#FF7D00', '#3370FF', '#00B42A', '#F53F3F', '#722ED1'][i % 5]
}

const getSoftwareIcon = (id) => softwareIcons[id] || '📦'

onMounted(() => {
  fetchUserRanking()
  fetchMyStats()
})
</script>

<style scoped>
.ranking-page { padding-bottom: 24px; }

/* ── Number switch transition ── */
.number-switch-enter-active { transition: all 0.35s cubic-bezier(0.34, 1.56, 0.64, 1); }
.number-switch-enter-from { transform: translateY(-20px); opacity: 0; }

/* ── Rank list transition ── */
.rank-list-enter-active {
  transition: opacity 0.32s ease, transform 0.32s ease;
}
.rank-list-enter-from {
  opacity: 0;
  transform: translateX(-12px);
}

/* ── Podium ── */
.podium {
  display: flex;
  justify-content: center;
  align-items: flex-end;
  gap: 0;
  margin: 16px 0 28px;
}

.podium-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  flex: 1;
  max-width: 140px;
}

.podium-avatar {
  position: relative;
}

.podium-crown {
  position: absolute;
  top: -14px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 18px;
  line-height: 1;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.15));
}

.podium-name {
  font-size: 13px;
  font-weight: 600;
  color: #1F2329;
  margin-top: 4px;
}

.podium-count {
  font-size: 12px;
  color: #8F959E;
}

.podium-base {
  width: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px 6px 0 0;
  color: #fff;
  font-size: 16px;
  font-weight: 800;
  margin-top: 4px;
}
.podium-base--first  { height: 56px; background: linear-gradient(160deg, #FF7D00 0%, #FFA940 100%); }
.podium-base--second { height: 44px; background: linear-gradient(160deg, #3370FF 0%, #7BA7FF 100%); }
.podium-base--third  { height: 34px; background: linear-gradient(160deg, #00B42A 0%, #52C41A 100%); }

/* ── Rank rows ── */
.rank-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-bottom: 1px solid #F0F1F2;
  transition: background 0.15s ease;
  animation: rank-row-in 0.35s ease both;
}

@keyframes rank-row-in {
  from { opacity: 0; transform: translateX(-10px); }
  to   { opacity: 1; transform: translateX(0); }
}

.rank-row:last-child { border-bottom: none; }
.rank-row:hover { background: #F7F8FA; }

.rank-row--me {
  background: linear-gradient(90deg, #EEF3FF 0%, rgba(238, 243, 255, 0) 100%);
  border-left: 3px solid #3370FF;
}

.rank-row__rank { width: 24px; text-align: center; }
.rank-medal      { font-size: 18px; }
.rank-number     { font-size: 14px; font-weight: 700; color: #8F959E; }

.rank-row__name {
  flex: 1;
  font-size: 14px;
  font-weight: 500;
  color: #1F2329;
  display: flex;
  align-items: center;
}

.rank-row__bar {
  width: 100px;
  height: 4px;
  background: #F0F1F2;
  border-radius: 2px;
  overflow: hidden;
}

.rank-bar-fill {
  height: 100%;
  border-radius: 2px;
  transition: width 0.8s cubic-bezier(0.4, 0, 0.2, 1);
}

.rank-bar-fill--animated {
  animation: bar-expand 1s cubic-bezier(0.4, 0, 0.2, 1) both;
}

@keyframes bar-expand {
  from { width: 0 !important; }
}

.rank-row__count { font-size: 13px; color: #1F2329; font-weight: 500; min-width: 48px; text-align: right; }
.rank-row__time  { font-size: 12px; color: #8F959E; min-width: 56px; text-align: right; }

/* ── Software Rank Cards ── */
.software-ranking-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-top: 16px;
}

.software-rank-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 18px;
  animation: stagger-in 0.35s ease both;
}

.software-rank__medal { font-size: 20px; width: 24px; text-align: center; }

.software-rank__icon {
  width: 44px; height: 44px;
  background: #F5F6F7;
  border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  font-size: 24px;
  transition: transform 0.2s ease;
}

.software-rank-card:hover .software-rank__icon {
  transform: scale(1.08) rotate(-3deg);
}

.software-rank__meta { flex: 1; }

.software-rank__name {
  font-size: 14px; font-weight: 600; color: #1F2329; margin-bottom: 8px;
}

.software-rank__bar-row {
  display: flex; align-items: center; gap: 10px;
}

.rank-bar-track {
  flex: 1; height: 6px; background: #F0F1F2; border-radius: 3px; overflow: hidden;
}

.rank-bar__pct { font-size: 12px; color: #8F959E; min-width: 32px; }

.software-rank__stats { text-align: right; }
.sw-stat       { font-size: 14px; font-weight: 600; color: #1F2329; }
.sw-stat--muted { font-size: 12px; color: #8F959E; font-weight: 400; }

/* ── My Ranking ── */
.my-ranking { margin-top: 20px; }

.my-ranking__body {
  display: flex; align-items: center; gap: 36px;
}

.my-rank-display { text-align: center; }

.my-rank-num {
  font-size: 36px; font-weight: 800; color: #3370FF; line-height: 1;
  font-variant-numeric: tabular-nums;
}

.my-rank-label { font-size: 12px; color: #8F959E; margin-top: 4px; }

.my-ranking__stats { display: flex; gap: 32px; }

.my-stat { text-align: center; }

.my-stat__val {
  font-size: 22px; font-weight: 700; color: #1F2329;
}

.my-stat__label { font-size: 12px; color: #8F959E; margin-top: 4px; }
</style>
