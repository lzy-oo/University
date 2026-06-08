<template>
  <div class="dashboard-page">
    <div class="dash-header">
      <div>
        <h2 class="dash-title">控制台工作区</h2>
        <p class="dash-desc">系统运营管理核心指标与运行态势</p>
      </div>
      <div class="dash-actions">
        <el-button class="btn-proj" type="primary" @click="goProjection">
          <el-icon><Monitor /></el-icon> 进入投屏
        </el-button>
        <el-button class="btn-refresh" :loading="loading" @click="loadOverview">
          <el-icon><Refresh /></el-icon> 刷新
        </el-button>
      </div>
    </div>

    <el-alert
      v-if="overview.scoped"
      type="info"
      :closable="false"
      show-icon
      class="dash-scope-alert"
      title="数据范围"
      description="当前仪表盘仅统计您可管理部门及其下级的人员、部门与操作记录，不含全组织数据。"
    />

    <el-row :gutter="12" class="stat-row">
      <el-col v-for="(card, i) in statCards" :key="card.key" :xs="12" :sm="8" :md="8" :lg="4">
        <div class="stat-card" :class="'stat-tone-' + (i % 6)">
          <div class="stat-icon-wrap">
            <el-icon :size="22"><component :is="card.icon" /></el-icon>
          </div>
          <div class="stat-main">
            <div class="stat-value">{{ card.value }}</div>
            <div class="stat-label">{{ card.label }}</div>
          </div>
          <div
            v-if="card.trend !== undefined && card.trend !== 0"
            class="stat-trend"
            :class="card.trend >= 0 ? 'up' : 'down'"
          >
            {{ card.trend >= 0 ? '+' : '' }}{{ card.trend }}%
          </div>
        </div>
      </el-col>
    </el-row>

    <div class="node-matrix">
      <div v-for="node in overview.nodeMatrix" :key="node.key" class="node-tile" :class="'node--' + node.status">
        <div class="node-body">
          <div class="node-label">{{ node.label }}</div>
          <div class="node-sub">{{ node.sub }}</div>
        </div>
        <span class="node-badge">{{ node.statusText }}</span>
      </div>
    </div>

    <el-row :gutter="12" class="chart-row">
      <el-col :xs="24" :lg="12">
        <div class="dash-panel">
          <div class="dash-panel-head">
            <span>近 7 日登录趋势</span>
            <span v-if="isEmptySeries(overview.loginTrend7d?.values)" class="panel-hint">统计登录日志与最后登录时间</span>
          </div>
          <div ref="login7dRef" class="chart-box" v-loading="loading" />
        </div>
      </el-col>
      <el-col :xs="24" :lg="12">
        <div class="dash-panel">
          <div class="dash-panel-head">
            <span>24 小时访问分布</span>
            <span v-if="isEmptySeries(overview.loginHourly24h?.values)" class="panel-hint">无登录记录时展示操作日志分布</span>
          </div>
          <div ref="hourlyRef" class="chart-box" v-loading="loading" />
        </div>
      </el-col>
      <el-col :xs="24" :lg="12">
        <div class="dash-panel">
          <div class="dash-panel-head">
            <span>模块操作占比</span>
            <span v-if="!overview.modulePie?.length" class="panel-hint">近 30 日无模块日志</span>
          </div>
          <div ref="modulePieRef" class="chart-box chart-box--pie" v-loading="loading" />
        </div>
      </el-col>
      <el-col :xs="24" :lg="12">
        <div class="dash-panel">
          <div class="dash-panel-head">登录 vs 操作</div>
          <div ref="compareRef" class="chart-box" v-loading="loading" />
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="12" class="chart-row">
      <el-col :xs="24" :lg="14">
        <div class="dash-panel">
          <div class="dash-panel-head">
            <span>用户活跃度</span>
            <el-radio-group v-model="activityPeriod" size="small" class="period-tabs" @change="onPeriodChange">
              <el-radio-button value="month">本月</el-radio-button>
              <el-radio-button value="week">本周</el-radio-button>
              <el-radio-button value="recent">最近</el-radio-button>
            </el-radio-group>
          </div>
          <div ref="activityChartRef" class="chart-box" v-loading="loading" />
        </div>
      </el-col>
      <el-col :xs="24" :lg="10">
        <div class="dash-panel">
          <div class="dash-panel-head"><span>角色分布</span></div>
          <div ref="roleChartRef" class="chart-box chart-box--pie" v-loading="loading" />
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="12">
      <el-col :xs="24" :lg="14">
        <div class="dash-panel">
          <div class="dash-panel-head">
            <span>最近操作</span>
            <el-button link type="primary" @click="go('/system/log')">查看全部</el-button>
          </div>
          <div v-if="overview.recentLogs.length" class="log-list">
            <div v-for="item in overview.recentLogs" :key="item.id" class="log-item">
              <div class="log-icon" :class="opClass(item.operation)">
                <el-icon><Document /></el-icon>
              </div>
              <div class="log-body">
                <div class="log-title">{{ formatLogTitle(item) }}</div>
                <div class="log-meta">{{ item.username }} · {{ timeAgo(item.createTime) }}</div>
              </div>
              <el-tag :type="opTagType(item.operation)" size="small" effect="dark">
                {{ item.operation }}
              </el-tag>
            </div>
          </div>
          <el-empty v-else description="暂无操作记录" :image-size="72" />
        </div>
      </el-col>
      <el-col :xs="24" :lg="10">
        <div class="dash-panel">
          <div class="dash-panel-head">
            <span>系统状态</span>
            <el-button link type="primary" @click="go('/system/config')">
              <el-icon><Setting /></el-icon> 运行设置
            </el-button>
          </div>
          <ul class="status-list">
            <li v-for="s in statusItems" :key="s.key">
              <span class="status-dot" :class="s.ok ? 'ok' : 'warn'" />
              <span class="status-name">{{ s.label }}</span>
              <span class="status-val">{{ s.value }}</span>
            </li>
          </ul>
          <div class="resource-block">
            <div class="resource-row">
              <span>CPU 使用率</span>
              <span>{{ overview.system.cpuPercent }}%</span>
            </div>
            <el-progress :percentage="overview.system.cpuPercent" :show-text="false" :stroke-width="10" color="#1677ff" />
          </div>
          <div class="resource-block">
            <div class="resource-row">
              <span>内存使用率</span>
              <span>{{ overview.system.memoryPercent }}%</span>
            </div>
            <el-progress :percentage="overview.system.memoryPercent" :show-text="false" :stroke-width="10" color="#722ed1" />
          </div>
        </div>
      </el-col>
    </el-row>

    <div class="quick-actions">
      <el-button type="primary" size="large" class="qa-btn" @click="go('/system/user')">
        <el-icon><Plus /></el-icon> 新增用户
      </el-button>
      <el-button type="success" size="large" class="qa-btn" @click="go('/system/role')">
        <el-icon><Plus /></el-icon> 新增角色
      </el-button>
      <el-button size="large" class="qa-btn qa-dept" @click="go('/system/department')">
        <el-icon><Plus /></el-icon> 新增部门
      </el-button>
      <el-button type="warning" size="large" class="qa-btn" @click="go('/system/log')">
        <el-icon><Document /></el-icon> 系统日志
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { storeToRefs } from 'pinia'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import dayjs from 'dayjs'
import relativeTime from 'dayjs/plugin/relativeTime'
import 'dayjs/locale/zh-cn'
import {
  User, Key, Menu as MenuIcon, OfficeBuilding, Document, Refresh, Plus, Setting,
  Monitor, Connection, TrendCharts, Calendar,
} from '@element-plus/icons-vue'
import { dashboardApi, type ActivityPeriod, type DashboardOverview, type DashboardRecentLog } from '@/api/dashboard'
import {
  barOption, lineOption, pieOption, dualLineOption,
} from '@/composables/useDashboardCharts'
import { ensureProChartTheme, getProChartTheme } from '@/utils/echartsProTheme'
import { usePreferencesStore } from '@/store/preferences'

dayjs.extend(relativeTime)
dayjs.locale('zh-cn')

const router = useRouter()
const { colorMode } = storeToRefs(usePreferencesStore())
const loading = ref(false)
const activityPeriod = ref<ActivityPeriod>('week')

const chartRefs = {
  login7d: ref<HTMLElement>(),
  hourly: ref<HTMLElement>(),
  modulePie: ref<HTMLElement>(),
  compare: ref<HTMLElement>(),
  activity: ref<HTMLElement>(),
  role: ref<HTMLElement>(),
}
const login7dRef = chartRefs.login7d
const hourlyRef = chartRefs.hourly
const modulePieRef = chartRefs.modulePie
const compareRef = chartRefs.compare
const activityChartRef = chartRefs.activity
const roleChartRef = chartRefs.role

const charts: Record<string, echarts.ECharts | null> = {}

const emptyOverview = (): DashboardOverview => ({
  userCount: 0,
  roleCount: 0,
  menuCount: 0,
  deptCount: 0,
  onlineUserCount: 0,
  todayLoginCount: 0,
  weekOperationCount: 0,
  monthOperationCount: 0,
  todayLogCount: 0,
  trends: { user: 0, role: 0, menu: 0, dept: 0 },
  activity: { labels: [], values: [] },
  loginTrend7d: { labels: [], values: [] },
  loginHourly24h: { labels: [], values: [] },
  modulePie: [],
  loginVsOperation: { labels: [], loginValues: [], operationValues: [] },
  nodeMatrix: [],
  roleDistribution: [],
  recentLogs: [],
  system: {
    service: 'running',
    database: 'connected',
    cache: 'normal',
    apiLatencyMs: 0,
    cpuPercent: 0,
    memoryPercent: 0,
    serverTime: '',
  },
})

const overview = reactive<DashboardOverview>(emptyOverview())

const statCards = computed(() => [
  { key: 'user', label: '用户总数', value: overview.userCount, trend: overview.trends.user, icon: User },
  { key: 'online', label: '在线用户', value: overview.onlineUserCount, icon: Connection },
  { key: 'login', label: '今日登录', value: overview.todayLoginCount, icon: Calendar },
  { key: 'week', label: '本周操作', value: overview.weekOperationCount, icon: TrendCharts },
  { key: 'role', label: '角色数量', value: overview.roleCount, trend: overview.trends.role, icon: Key },
  { key: 'dept', label: '部门数量', value: overview.deptCount, trend: overview.trends.dept, icon: OfficeBuilding },
])

const statusItems = computed(() => {
  const sys = overview.system
  return [
    { key: 'service', label: '服务状态', value: sys.service === 'running' ? '运行中' : '异常', ok: sys.service === 'running' },
    { key: 'db', label: '数据库', value: sys.database === 'connected' ? '已连接' : '异常', ok: sys.database === 'connected' },
    { key: 'cache', label: '缓存', value: sys.cache === 'normal' ? '正常' : '异常', ok: sys.cache === 'normal' },
    { key: 'api', label: 'API 响应', value: `${sys.apiLatencyMs}ms`, ok: sys.apiLatencyMs < 500 },
  ]
})

function initChart(key: string, el?: HTMLElement) {
  if (!el) return null
  if (!charts[key]) {
    ensureProChartTheme()
    charts[key] = echarts.init(el, getProChartTheme(), { renderer: 'canvas' })
  }
  return charts[key]
}

function safeSeries(s?: { labels?: string[]; values?: number[] }) {
  return { labels: s?.labels ?? [], values: s?.values ?? [] }
}

function renderAllCharts() {
  try {
    const login7d = safeSeries(overview.loginTrend7d)
    const hourly = safeSeries(overview.loginHourly24h)
    const activity = safeSeries(overview.activity)
    const lv = overview.loginVsOperation ?? { labels: [], loginValues: [], operationValues: [] }
    initChart('login7d', login7dRef.value)?.setOption(
      lineOption(login7d.labels, login7d.values, '登录'), true)
    initChart('hourly', hourlyRef.value)?.setOption(
      barOption(hourly.labels, hourly.values, '登录'), true)
    initChart('modulePie', modulePieRef.value)?.setOption(pieOption(overview.modulePie ?? []), true)
    initChart('compare', compareRef.value)?.setOption(
      dualLineOption(lv.labels ?? [], lv.loginValues ?? [], lv.operationValues ?? []), true)
    initChart('activity', activityChartRef.value)?.setOption(
      lineOption(activity.labels, activity.values, '操作'), true)
    initChart('role', roleChartRef.value)?.setOption(
      pieOption(overview.roleDistribution ?? [], String(overview.roleCount ?? 0)), true)
  } catch {
    /* 图表渲染失败不阻断整页 */
  }
}

function opTagType(op: string) {
  if (op.includes('新增')) return 'success'
  if (op.includes('删除')) return 'danger'
  return 'primary'
}
function opClass(op: string) {
  if (op.includes('新增')) return 'op-add'
  if (op.includes('删除')) return 'op-del'
  return 'op-edit'
}
function formatLogTitle(item: DashboardRecentLog) {
  return `${item.module} · ${item.operation}`
}
function timeAgo(t: string) {
  return t ? dayjs(t).fromNow() : '—'
}
function isEmptySeries(values?: number[]) {
  return !values?.length || values.every((v) => v === 0)
}

function go(path: string) {
  router.push(path)
}
function goProjection() {
  const route = router.resolve({ path: '/dashboard/projection' })
  window.open(route.href, '_blank')
}

function handleResize() {
  Object.values(charts).forEach((c) => c?.resize())
}

async function loadOverview() {
  loading.value = true
  try {
    const res = await dashboardApi.overview(activityPeriod.value)
    Object.assign(overview, emptyOverview(), res.data)
    if (!overview.nodeMatrix?.length) overview.nodeMatrix = []
    await nextTick()
    renderAllCharts()
  } catch {
    Object.assign(overview, emptyOverview())
  } finally {
    loading.value = false
  }
}

function onPeriodChange() {
  loadOverview()
}

function disposeCharts() {
  Object.keys(charts).forEach((k) => {
    charts[k]?.dispose()
    charts[k] = null
  })
}

watch(colorMode, async () => {
  disposeCharts()
  await nextTick()
  renderAllCharts()
})

onMounted(() => {
  loadOverview()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  Object.keys(charts).forEach((k) => {
    charts[k]?.dispose()
    charts[k] = null
  })
})
</script>

<style scoped lang="scss">
.dashboard-page {
  min-height: 100%;
  box-sizing: border-box;
  margin: -8px 0 0; // 与 pro-page-content 内边距协调
}

.dash-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 20px;
  padding: 28px 28px 24px;
  border-radius: 12px;
  background: linear-gradient(105deg, #1677ff 0%, #4096ff 55%, #69b1ff 100%);
  box-shadow: 0 4px 16px rgba(22, 119, 255, 0.25);
  position: relative;
  overflow: hidden;

  &::after {
    content: '';
    position: absolute;
    right: -30px;
    top: -50px;
    width: 180px;
    height: 180px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.1);
  }
}
.dash-actions {
  display: flex;
  gap: 10px;
  align-items: center;
  position: relative;
  z-index: 1;
}
.btn-proj {
  font-weight: 600;
  background: #fff !important;
  color: #1677ff !important;
  border: none !important;
}
.btn-refresh {
  background: rgba(255, 255, 255, 0.2) !important;
  border: 1px solid rgba(255, 255, 255, 0.5) !important;
  color: #fff !important;
}
.dash-title {
  margin: 0;
  font-size: 24px;
  font-weight: 700;
  color: #fff;
  padding-left: 0;
  border-left: none;
  position: relative;
  z-index: 1;
}
.dash-desc {
  margin: 8px 0 0;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.9);
  position: relative;
  z-index: 1;
}

.dash-scope-alert {
  margin-bottom: 16px;
}

.stat-row { margin-bottom: 16px; }
.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 20px 18px;
  border-radius: 12px;
  margin-bottom: 12px;
  background: #fff;
  border: 1px solid #f0f0f0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  transition: box-shadow 0.2s, transform 0.2s;
  &:hover {
    box-shadow: 0 6px 16px rgba(22, 119, 255, 0.1);
    transform: translateY(-2px);
  }
}
.stat-tone-0 .stat-icon-wrap { background: #e6f4ff; color: #1677ff; }
.stat-tone-1 .stat-icon-wrap { background: #e6fffb; color: #13c2c2; }
.stat-tone-2 .stat-icon-wrap { background: #f9f0ff; color: #722ed1; }
.stat-tone-3 .stat-icon-wrap { background: #fff7e6; color: #fa8c16; }
.stat-tone-4 .stat-icon-wrap { background: #f6ffed; color: #52c41a; }
.stat-tone-5 .stat-icon-wrap { background: #fff1f0; color: #ff4d4f; }
.stat-icon-wrap {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.stat-value {
  font-size: 30px;
  font-weight: 700;
  color: #262626;
  font-variant-numeric: tabular-nums;
  line-height: 1.1;
}
.stat-label { font-size: 13px; color: #8c8c8c; margin-top: 4px; }
.stat-trend {
  margin-left: auto;
  font-size: 12px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 12px;
  &.up { background: #f6ffed; color: #52c41a; }
  &.down { background: #fff1f0; color: #ff4d4f; }
}

.node-matrix {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
  margin-bottom: 16px;
  @media (max-width: 1200px) { grid-template-columns: repeat(3, 1fr); }
  @media (max-width: 768px) { grid-template-columns: 1fr 1fr; }
}
.node-tile {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 14px 16px;
  border-radius: 12px;
  background: #fff;
  border: 1px solid #f0f0f0;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}
.node-label { font-size: 14px; font-weight: 600; color: #262626; }
.node-sub { font-size: 12px; color: #8c8c8c; margin-top: 4px; }
.node-badge {
  flex-shrink: 0;
  font-size: 12px;
  font-weight: 500;
  padding: 4px 10px;
  border-radius: 20px;
  background: #e6f4ff;
  color: #1677ff;
}
.node--stable .node-badge { background: #f6ffed; color: #52c41a; }
.node--orchestrating .node-badge { background: #f9f0ff; color: #722ed1; }
.node--monitoring .node-badge { background: #fff7e6; color: #fa8c16; }
.node--online .node-badge { background: #e6fffb; color: #13c2c2; }
.node--covering .node-badge { background: #e6f4ff; color: #1677ff; }

.dash-panel {
  background: #fff;
  border: 1px solid #f0f0f0;
  border-radius: 12px;
  margin-bottom: 12px;
  padding: 16px 18px 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}
.dash-panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  font-size: 15px;
  font-weight: 600;
  color: #262626;
  margin-bottom: 10px;
}
.panel-hint {
  font-size: 12px;
  font-weight: 400;
  color: #8c8c8c;
}
.period-tabs {
  :deep(.el-radio-button__original-radio:checked + .el-radio-button__inner) {
    background: #1677ff;
    border-color: #1677ff;
  }
}
.chart-box {
  height: 280px;
  width: 100%;
}
.chart-box--pie { height: 300px; }

.log-list { display: flex; flex-direction: column; gap: 2px; }
.log-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 10px;
  border-radius: 8px;
  transition: background 0.2s;
  &:hover { background: #fafafa; }
}
.log-icon {
  width: 38px;
  height: 38px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  &.op-add { background: #f6ffed; color: #52c41a; }
  &.op-edit { background: #e6f4ff; color: #1677ff; }
  &.op-del { background: #fff1f0; color: #ff4d4f; }
}
.log-body { flex: 1; min-width: 0; }
.log-title { font-size: 14px; font-weight: 500; color: #262626; }
.log-meta { font-size: 12px; color: #8c8c8c; margin-top: 4px; }

.status-list {
  list-style: none;
  margin: 0 0 14px;
  padding: 0;
  li {
    display: flex;
    align-items: center;
    padding: 10px 0;
    border-bottom: 1px solid #f5f5f5;
    &:last-child { border-bottom: none; }
  }
}
.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-right: 10px;
  &.ok { background: #52c41a; }
  &.warn { background: #faad14; }
}
.status-name { flex: 1; font-size: 14px; color: #595959; }
.status-val { font-size: 14px; font-weight: 500; color: #262626; }
.resource-block {
  margin-top: 12px;
  .resource-row {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    color: #595959;
    margin-bottom: 8px;
    span:last-child { color: #262626; font-weight: 600; }
  }
}

.quick-actions {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-top: 16px;
  @media (max-width: 992px) { grid-template-columns: repeat(2, 1fr); }
}
.qa-btn {
  width: 100%;
  height: 48px;
  font-size: 15px;
  font-weight: 500;
  border-radius: 10px;
}
.qa-dept {
  background: #fff !important;
  border: 1px solid #d9d9d9 !important;
  color: #595959 !important;
  &:hover {
    border-color: #1677ff !important;
    color: #1677ff !important;
  }
}
</style>
