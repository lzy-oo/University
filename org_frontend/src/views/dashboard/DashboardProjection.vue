<template>
  <div class="projection-root">
    <header class="proj-header">
      <h1>组织架构运行态势 · 投屏</h1>
      <div class="proj-meta">
        <span>{{ clock }}</span>
        <el-button text class="proj-close" @click="closeWindow">退出投屏</el-button>
      </div>
    </header>

    <div class="proj-stats">
      <div v-for="s in topStats" :key="s.label" class="proj-stat">
        <div class="proj-stat-val">{{ s.value }}</div>
        <div class="proj-stat-lbl">{{ s.label }}</div>
      </div>
    </div>

    <div class="proj-nodes">
      <div v-for="n in overview.nodeMatrix" :key="n.key" class="proj-node">
        <span class="proj-node-title">{{ n.label }}</span>
        <span class="proj-node-sub">{{ n.sub }}</span>
        <span class="proj-node-badge">{{ n.statusText }}</span>
      </div>
    </div>

    <div class="proj-charts">
      <div class="proj-chart"><div class="proj-chart-title">7 日登录</div><div ref="c1" class="proj-chart-body" /></div>
      <div class="proj-chart"><div class="proj-chart-title">24h 分布</div><div ref="c2" class="proj-chart-body" /></div>
      <div class="proj-chart"><div class="proj-chart-title">模块占比</div><div ref="c3" class="proj-chart-body" /></div>
      <div class="proj-chart"><div class="proj-chart-title">登录/操作</div><div ref="c4" class="proj-chart-body" /></div>
      <div class="proj-chart"><div class="proj-chart-title">活跃度</div><div ref="c5" class="proj-chart-body" /></div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import dayjs from 'dayjs'
import { dashboardApi, type DashboardOverview } from '@/api/dashboard'
import { barOption, lineOption, pieOption, dualLineOption } from '@/composables/useDashboardCharts'
import { ensureProChartTheme, getProChartTheme } from '@/utils/echartsProTheme'

const overview = reactive<Partial<DashboardOverview>>({})
const clock = ref('')
const c1 = ref<HTMLElement>()
const c2 = ref<HTMLElement>()
const c3 = ref<HTMLElement>()
const c4 = ref<HTMLElement>()
const c5 = ref<HTMLElement>()
const instances: echarts.ECharts[] = []
let timer: ReturnType<typeof setInterval> | null = null
let clockTimer: ReturnType<typeof setInterval> | null = null

const topStats = computed(() => [
  { label: '用户', value: overview.userCount ?? 0 },
  { label: '在线', value: overview.onlineUserCount ?? 0 },
  { label: '今日登录', value: overview.todayLoginCount ?? 0 },
  { label: '本周操作', value: overview.weekOperationCount ?? 0 },
  { label: '角色', value: overview.roleCount ?? 0 },
  { label: '部门', value: overview.deptCount ?? 0 },
])

function closeWindow() {
  window.close()
}

function renderCharts() {
  const pairs: [HTMLElement | undefined, echarts.EChartsOption][] = [
    [c1.value, lineOption(overview.loginTrend7d?.labels || [], overview.loginTrend7d?.values || [])],
    [c2.value, barOption(overview.loginHourly24h?.labels || [], overview.loginHourly24h?.values || [])],
    [c3.value, pieOption(overview.modulePie || [])],
    [c4.value, dualLineOption(
      overview.loginVsOperation?.labels || [],
      overview.loginVsOperation?.loginValues || [],
      overview.loginVsOperation?.operationValues || [],
    )],
    [c5.value, lineOption(overview.activity?.labels || [], overview.activity?.values || [])],
  ]
  pairs.forEach(([el, opt], i) => {
    if (!el) return
    let chart = instances[i]
    if (!chart) {
      ensureProChartTheme()
      ensureProChartTheme()
      chart = echarts.init(el, getProChartTheme())
      instances[i] = chart
    }
    chart.setOption(opt, true)
  })
}

async function load() {
  const res = await dashboardApi.overview('week')
  Object.assign(overview, res.data)
  await nextTick()
  renderCharts()
}

function tickClock() {
  clock.value = dayjs().format('YYYY-MM-DD HH:mm:ss')
}

onMounted(() => {
  document.documentElement.style.overflow = 'hidden'
  tickClock()
  clockTimer = setInterval(tickClock, 1000)
  load()
  timer = setInterval(load, 60000)
  window.addEventListener('resize', () => instances.forEach((c) => c.resize()))
})

onBeforeUnmount(() => {
  if (timer) clearInterval(timer)
  if (clockTimer) clearInterval(clockTimer)
  instances.forEach((c) => c.dispose())
})
</script>

<style scoped lang="scss">
.projection-root {
  min-height: 100vh;
  background: linear-gradient(180deg, #161f2e 0%, #141b2d 100%);
  color: #f0f4f8;
  padding: 20px 24px 28px;
  box-sizing: border-box;
}
.proj-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  h1 {
    margin: 0;
    font-size: 26px;
    font-weight: 700;
    letter-spacing: 2px;
    background: linear-gradient(90deg, #00d4ff, #7c5cff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
}
.proj-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 14px;
  color: #9aa0a6;
}
.proj-close { color: #00d4ff !important; }

.proj-stats {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}
.proj-stat {
  text-align: center;
  padding: 16px;
  background: #1e2a3d;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
}
.proj-stat-val {
  font-size: 32px;
  font-weight: 700;
  color: #36cfc9;
}
.proj-stat-lbl {
  font-size: 13px;
  color: #8b95a8;
  margin-top: 4px;
}

.proj-nodes {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 10px;
  margin-bottom: 16px;
}
.proj-node {
  padding: 12px;
  background: #121a24;
  border-radius: 6px;
  border-left: 3px solid #00d4ff;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.proj-node-title { font-weight: 600; font-size: 13px; }
.proj-node-sub { font-size: 11px; color: #9aa0a6; }
.proj-node-badge { font-size: 11px; color: #00d4ff; }

.proj-charts {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}
.proj-chart {
  background: #1a2332;
  border: 1px solid rgba(0, 212, 255, 0.12);
  border-radius: 8px;
  padding: 10px 12px 4px;
}
.proj-chart-title {
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 4px;
}
.proj-chart-body {
  height: 220px;
}
</style>
