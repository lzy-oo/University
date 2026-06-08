<template>
  <div class="page-container nl2sql-query-page">
    <el-card shadow="never" class="config-card">
      <div class="config-bar">
        <span class="config-label">查询配置</span>
        <el-select v-model="datasourceId" placeholder="数据源" style="width: 200px;">
          <el-option v-for="d in datasources" :key="d.id" :label="d.dsName" :value="d.id" />
        </el-select>
        <el-select v-model="modelId" placeholder="大模型" style="width: 200px;">
          <el-option v-for="m in models" :key="m.id" :label="m.modelName" :value="m.id" />
        </el-select>
        <el-select v-model="chartType" placeholder="图表类型" style="width: 140px;">
          <el-option label="柱状图" value="bar" />
          <el-option label="折线图" value="line" />
          <el-option label="饼图" value="pie" />
          <el-option label="表格" value="table" />
        </el-select>
      </div>
    </el-card>

    <div class="main-layout">
      <aside class="history-panel">
        <div class="panel-head">
          <span class="panel-title">查询历史</span>
          <el-radio-group v-model="historyTab" size="small" @change="loadHistory">
            <el-radio-button value="all">全部</el-radio-button>
            <el-radio-button value="favorite">收藏</el-radio-button>
          </el-radio-group>
        </div>
        <div v-loading="historyLoading" class="history-list">
          <div
            v-for="h in histories"
            :key="h.id"
            class="history-item"
            :class="{ active: activeHistoryId === h.id }"
            @click="openHistory(h)"
          >
            <div class="history-q">{{ h.question }}</div>
            <div class="history-meta">
              <el-tag :type="h.status === 1 ? 'success' : 'danger'" size="small">
                {{ h.status === 1 ? '成功' : '失败' }}
              </el-tag>
              <span>{{ formatTime(h.createTime) }}</span>
            </div>
          </div>
          <el-empty v-if="!histories.length" description="暂无历史" :image-size="64" />
        </div>
      </aside>

      <section class="chat-panel">
        <div class="chat-messages" ref="msgRef">
          <div v-if="!messages.length" class="welcome">
            <h3>自然语言查询</h3>
            <p>用中文描述你想查的数据，系统自动生成 SQL 并展示结果。</p>
            <div class="chips">
              <el-tag
                v-for="q in sampleQuestions"
                :key="q"
                class="chip"
                effect="plain"
                @click="fillQuestion(q)"
              >
                {{ q }}
              </el-tag>
            </div>
          </div>
          <div v-for="(msg, idx) in messages" :key="idx" :class="['msg', msg.role]">
            <div class="bubble">{{ msg.text }}</div>
            <template v-if="msg.result">
              <div v-if="msg.result.analysis" class="analysis-block">
                <div class="analysis-head">分析结论</div>
                <p class="analysis-text">{{ msg.result.analysis }}</p>
                <div v-if="msg.result.suggestFollowups?.length" class="followup-chips">
                  <span class="followup-label">建议追问：</span>
                  <el-tag
                    v-for="fq in msg.result.suggestFollowups"
                    :key="fq"
                    class="chip"
                    effect="plain"
                    @click="fillQuestion(fq)"
                  >
                    {{ fq }}
                  </el-tag>
                </div>
              </div>
              <div class="sql-block">
                <div class="sql-head">
                  <span>生成 SQL</span>
                  <el-button link type="primary" size="small" @click="copySql(msg.result.sql)">复制</el-button>
                </div>
                <pre>{{ msg.result.sql }}</pre>
              </div>
              <ResultChart
                v-if="msg.result.chartType !== 'table'"
                :chart-type="msg.result.chartType"
                :columns="msg.result.columns"
                :rows="msg.result.rows"
              />
              <el-table :data="tableData(msg.result)" size="small" stripe max-height="280" class="result-table">
                <el-table-column
                  v-for="col in msg.result.columns"
                  :key="col"
                  :prop="col"
                  :label="col"
                  min-width="100"
                  show-overflow-tooltip
                />
              </el-table>
              <div class="result-meta">
                {{ msg.result.rowCount }} 行 · {{ msg.result.durationMs }} ms
                <el-button link type="primary" @click="exportResult(msg.result.historyId, 'json')">JSON</el-button>
                <el-button link type="primary" @click="exportResult(msg.result.historyId, 'xlsx')">Excel</el-button>
                <el-button link type="primary" @click="exportResult(msg.result.historyId, 'markdown')">Markdown</el-button>
                <el-button link @click="toggleResultFavorite(msg.result.historyId)">收藏</el-button>
              </div>
            </template>
          </div>
        </div>
        <div class="chat-input">
          <el-input
            v-model="question"
            type="textarea"
            :rows="2"
            placeholder="请输入您的问题，Enter 发送，Ctrl+Enter 换行"
            @keydown.enter="onEnter"
          />
          <el-button type="primary" :loading="running" @click="send">发送</el-button>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import dayjs from 'dayjs'
import { ElMessage } from 'element-plus'
import { nl2sqlApi } from '@/api/nl2sql'
import ResultChart from '@/components/nl2sql/ResultChart.vue'
import type { Nl2sqlDatasource, Nl2sqlExecuteResult, Nl2sqlHistory, Nl2sqlModel } from '@/types/nl2sql'

interface ChatMsg {
  role: 'user' | 'assistant'
  text: string
  result?: Nl2sqlExecuteResult
}

const datasources = ref<Nl2sqlDatasource[]>([])
const models = ref<Nl2sqlModel[]>([])
const datasourceId = ref<number>()
const modelId = ref<number>()
const chartType = ref('bar')
const question = ref('')
const running = ref(false)
const messages = ref<ChatMsg[]>([])
const histories = ref<Nl2sqlHistory[]>([])
const historyLoading = ref(false)
const historyTab = ref<'all' | 'favorite'>('all')
const activeHistoryId = ref<number>()
const msgRef = ref<HTMLElement>()

const CONFIG_KEY = 'nl2sql_query_config'

const sampleQuestions = [
  '销售额最高的两名员工是谁',
  '2024年各月销售额趋势',
  '各产品类别销量占比',
]

function formatTime(t?: string) {
  return t ? dayjs(t).format('MM-DD HH:mm') : ''
}

function tableData(r: Nl2sqlExecuteResult) {
  return r.rows.map((row) => {
    const obj: Record<string, unknown> = {}
    r.columns.forEach((c, i) => { obj[c] = row[i] })
    return obj
  })
}

function fillQuestion(q: string) {
  question.value = q
}

function historyToResult(h: Nl2sqlHistory): Nl2sqlExecuteResult {
  const preview = h.resultPreview || { columns: [], rows: [] }
  return {
    sql: h.generatedSql || '',
    columns: preview.columns || [],
    rows: (preview.rows || []) as unknown[][],
    chartType: h.chartType || 'table',
    rowCount: h.rowCount || 0,
    durationMs: h.durationMs || 0,
    historyId: h.id,
    analysis: preview.analysis,
    suggestFollowups: preview.suggestFollowups,
  }
}

async function openHistory(h: Nl2sqlHistory) {
  activeHistoryId.value = h.id
  question.value = h.question
  if (h.datasource && datasources.value.some((d) => d.id === h.datasource)) {
    datasourceId.value = h.datasource
  }
  if (h.model && models.value.some((m) => m.id === h.model)) {
    modelId.value = h.model
  }
  if (h.chartType) chartType.value = h.chartType

  const msgs: ChatMsg[] = [{ role: 'user', text: h.question }]
  if (h.status === 1 && h.generatedSql) {
    const result = historyToResult(h)
    msgs.push({
      role: 'assistant',
      text: result.analysis || `查询完成，共 ${result.rowCount} 行。`,
      result,
    })
  } else {
    msgs.push({
      role: 'assistant',
      text: h.errorMsg || '查询失败，请检查模型、数据源或改写问题。',
    })
  }
  messages.value = msgs
  await nextTick()
  msgRef.value?.scrollTo({ top: 0, behavior: 'smooth' })
}

function onEnter(e: KeyboardEvent) {
  if (e.ctrlKey) return
  e.preventDefault()
  send()
}

function loadSavedConfig() {
  try {
    const raw = localStorage.getItem(CONFIG_KEY)
    if (!raw) return null
    return JSON.parse(raw) as { datasourceId?: number; modelId?: number; chartType?: string }
  } catch {
    return null
  }
}

function saveConfig() {
  localStorage.setItem(CONFIG_KEY, JSON.stringify({
    datasourceId: datasourceId.value,
    modelId: modelId.value,
    chartType: chartType.value,
  }))
}

async function loadOptions() {
  const saved = loadSavedConfig()
  const [dsRes, mRes] = await Promise.all([
    nl2sqlApi.datasource.list({ page: 1, pageSize: 100, status: 1 }),
    nl2sqlApi.model.list({ page: 1, pageSize: 100, status: 1, modelPurpose: 'chat' }),
  ])
  datasources.value = dsRes.data.records
  models.value = mRes.data.records.filter((m) => m.modelPurpose === 'chat')
  const dsMatch = saved?.datasourceId && datasources.value.some((d) => d.id === saved.datasourceId)
  const mMatch = saved?.modelId && models.value.some((m) => m.id === saved.modelId)
  if (dsMatch) datasourceId.value = saved!.datasourceId
  else if (!datasourceId.value) {
    const biz = datasources.value.find(
      (d) => d.databaseName === 'db_analysis' || d.dsName.includes('销售') || d.dsName.includes('业务'),
    )
    datasourceId.value = biz?.id || datasources.value[0]?.id
  }
  if (mMatch) modelId.value = saved!.modelId
  else if (!modelId.value) {
    const def = models.value.find((m) => m.isDefault) || models.value[0]
    if (def) modelId.value = def.id
  }
  if (saved?.chartType) chartType.value = saved.chartType
}

async function loadHistory() {
  historyLoading.value = true
  try {
    const params: Record<string, unknown> = { page: 1, pageSize: 20 }
    if (historyTab.value === 'favorite') params.is_favorite = true
    const res = await nl2sqlApi.history.list(params)
    histories.value = res.data.records
  } finally {
    historyLoading.value = false
  }
}

async function send() {
  const q = question.value.trim()
  if (!q) return
  if (!datasourceId.value || !modelId.value) {
    ElMessage.warning('请选择数据源和大模型')
    return
  }
  messages.value.push({ role: 'user', text: q })
  question.value = ''
  running.value = true
  await nextTick()
  msgRef.value?.scrollTo({ top: msgRef.value.scrollHeight, behavior: 'smooth' })
  try {
    const res = await nl2sqlApi.query.execute({
      datasourceId: datasourceId.value,
      modelId: modelId.value,
      question: q,
      chartType: chartType.value,
    })
    const summary = res.data.analysis
      ? res.data.analysis
      : `查询完成，共 ${res.data.rowCount} 行。`
    messages.value.push({
      role: 'assistant',
      text: summary,
      result: res.data,
    })
    activeHistoryId.value = res.data.historyId
    await loadHistory()
  } catch {
    messages.value.push({ role: 'assistant', text: '查询失败，请检查模型、数据源或改写问题。' })
  } finally {
    running.value = false
    await nextTick()
    msgRef.value?.scrollTo({ top: msgRef.value.scrollHeight, behavior: 'smooth' })
  }
}

function copySql(sql: string) {
  navigator.clipboard.writeText(sql)
  ElMessage.success('已复制 SQL')
}

function exportResult(historyId: number, fmt: 'json' | 'xlsx' | 'markdown') {
  if (fmt === 'xlsx') nl2sqlApi.history.exportExcel(historyId)
  else if (fmt === 'markdown') nl2sqlApi.history.exportMarkdown(historyId)
  else nl2sqlApi.history.exportJson(historyId)
}

async function toggleResultFavorite(historyId: number) {
  await nl2sqlApi.history.favorite(historyId, true)
  ElMessage.success('已收藏')
  await loadHistory()
}

watch([datasourceId, modelId, chartType], saveConfig)

onMounted(async () => {
  await loadOptions()
  await loadHistory()
})
</script>

<style scoped lang="scss">
@use '@/styles/page.scss';

.config-card {
  margin-bottom: 12px;
}
.config-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.config-label {
  font-weight: 600;
  margin-right: 8px;
}
.main-layout {
  display: flex;
  gap: 12px;
  min-height: 560px;
}
.history-panel {
  width: 260px;
  flex-shrink: 0;
  background: var(--el-bg-color);
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 8px;
  padding: 12px;
}
.panel-head {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 10px;
}
.panel-title {
  font-weight: 600;
}
.history-item {
  padding: 8px;
  border-radius: 6px;
  cursor: pointer;
  margin-bottom: 6px;
  &:hover,
  &.active {
    background: var(--el-fill-color-light);
  }
  &.active {
    box-shadow: inset 3px 0 0 var(--el-color-primary);
  }
}
.history-q {
  font-size: 13px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.history-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 4px;
  font-size: 12px;
  color: var(--el-text-color-secondary);
}
.chat-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 8px;
  background: var(--el-bg-color);
  min-width: 0;
}
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}
.welcome {
  text-align: center;
  padding: 48px 16px;
  color: var(--el-text-color-secondary);
  .chips {
    margin-top: 16px;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
  }
  .chip {
    cursor: pointer;
  }
}
.msg {
  margin-bottom: 16px;
  &.user .bubble {
    margin-left: auto;
    background: var(--el-color-primary-light-9);
    color: var(--el-color-primary);
  }
  &.assistant .bubble {
    background: var(--el-fill-color-light);
  }
}
.bubble {
  max-width: 85%;
  padding: 10px 14px;
  border-radius: 10px;
  font-size: 14px;
  line-height: 1.5;
}
.sql-block {
  margin-top: 10px;
  background: #1e1e1e;
  color: #d4d4d4;
  border-radius: 8px;
  padding: 10px;
  font-size: 12px;
  pre {
    margin: 0;
    white-space: pre-wrap;
    word-break: break-all;
  }
}
.sql-head {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
  color: #9cdcfe;
}
.analysis-block {
  margin-top: 10px;
  padding: 12px 14px;
  border-radius: 8px;
  background: var(--el-color-success-light-9);
  border: 1px solid var(--el-color-success-light-5);
}
.analysis-head {
  font-weight: 600;
  font-size: 13px;
  margin-bottom: 6px;
  color: var(--el-color-success-dark-2);
}
.analysis-text {
  margin: 0;
  font-size: 14px;
  line-height: 1.6;
  color: var(--el-text-color-primary);
}
.followup-chips {
  margin-top: 10px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}
.followup-label {
  font-size: 12px;
  color: var(--el-text-color-secondary);
}
.followup-chips .chip {
  cursor: pointer;
}
.result-table {
  margin-top: 10px;
}
.result-meta {
  margin-top: 8px;
  font-size: 12px;
  color: var(--el-text-color-secondary);
}
.chat-input {
  display: flex;
  gap: 10px;
  padding: 12px;
  border-top: 1px solid var(--el-border-color-lighter);
  align-items: flex-end;
}
</style>
