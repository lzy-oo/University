<template>
  <div class="nl2sql-chart-wrap">
    <el-alert
      v-if="chartHint"
      :title="chartHint"
      type="warning"
      :closable="false"
      show-icon
      class="chart-hint"
    />
    <div v-show="!chartHint" ref="chartRef" class="nl2sql-chart" />
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { ensureProChartTheme, getProChartTheme } from '@/utils/echartsProTheme'

const props = defineProps<{
  chartType: string
  columns: string[]
  rows: unknown[][]
}>()

const chartRef = ref<HTMLElement>()
const chartHint = ref('')
let chart: echarts.ECharts | null = null

const METRIC_NAME_RE = /amount|salary|count|total|sum|num|qty|price|sales|营收|金额|数量|总额|月薪|天数|days|score|rate|人均/i

function isNumericValue(value: unknown): boolean {
  if (value == null || value === '') return false
  const text = String(value).trim()
  if (!text) return false
  return !Number.isNaN(Number(text))
}

function isDateLike(value: unknown): boolean {
  return /^\d{4}[-/]\d{1,2}[-/]\d{1,2}/.test(String(value ?? '').trim())
}

function columnNumericRatio(colIdx: number): number {
  const sample = props.rows.slice(0, Math.min(props.rows.length, 30))
  if (!sample.length) return 0
  const hits = sample.filter((row) => isNumericValue(row[colIdx])).length
  return hits / sample.length
}

/** 跳过 id、employee_id、部门ID 等技术字段 */
function isTechnicalIdColumn(colName: string): boolean {
  const raw = colName.trim()
  const lower = raw.toLowerCase()
  if (lower === 'id') return true
  if (/_id$/.test(lower)) return true
  if (/^(员工|客户|产品|部门|订单)?id$/i.test(raw)) return true
  if (/编号$/.test(raw)) return true
  return false
}

/** 数值列且每行唯一整数，多半是主键 */
function isLikelyPrimaryKeyColumn(colIdx: number): boolean {
  if (columnNumericRatio(colIdx) < 0.8) return false
  const values = props.rows.map((row) => row[colIdx])
  if (!values.every((v) => isNumericValue(v))) return false
  const nums = values.map((v) => Number(v))
  if (nums.some((n) => !Number.isInteger(n))) return false
  return new Set(nums).size === nums.length
}

function isMetricColumn(colName: string): boolean {
  return METRIC_NAME_RE.test(colName)
}

function categoryColumnScore(colName: string, colIdx: number): number {
  if (isTechnicalIdColumn(colName)) return -1000
  if (isLikelyPrimaryKeyColumn(colIdx)) return -500

  if (/状态|status|类型|type|类别|category|考勤/.test(colName)) return 100
  if (/部门|department|dept|区域|region/.test(colName)) return 90
  if (/姓名|名称|name|员工|客户|产品|经理|负责人/.test(colName)) return 85
  if (/日期|date|时间|time/.test(colName)) return 70
  if (columnNumericRatio(colIdx) >= 0.6) return 5
  return 40
}

function metricColumnScore(colName: string, colIdx: number): number {
  if (isTechnicalIdColumn(colName)) return -1000
  if (isLikelyPrimaryKeyColumn(colIdx) && !isMetricColumn(colName)) return -500
  if (columnNumericRatio(colIdx) < 0.6) return -100

  let score = 80
  if (isMetricColumn(colName)) score += 200
  return score
}

function findBestMetricColumn(): number {
  let best = -1
  let bestScore = -Infinity
  for (let i = 0; i < props.columns.length; i += 1) {
    const score = metricColumnScore(props.columns[i], i)
    if (score > bestScore) {
      bestScore = score
      best = i
    }
  }
  return bestScore > 0 ? best : -1
}

function findBestCategoryColumn(excludeCol = -1): number {
  let best = -1
  let bestScore = -Infinity
  for (let i = 0; i < props.columns.length; i += 1) {
    if (i === excludeCol) continue
    const score = categoryColumnScore(props.columns[i], i)
    if (score > bestScore) {
      bestScore = score
      best = i
    }
  }
  return bestScore > 0 ? best : -1
}

function findDateColumn(excludeCol = -1): number {
  for (let i = 0; i < props.columns.length; i += 1) {
    if (i === excludeCol) continue
    if (isTechnicalIdColumn(props.columns[i])) continue
    const ratio = props.rows.filter((row) => isDateLike(row[i])).length / props.rows.length
    if (ratio >= 0.6 || /日期|date|时间|time/.test(props.columns[i])) return i
  }
  return -1
}

function aggregateCategory(colIdx: number) {
  const counter = new Map<string, number>()
  for (const row of props.rows) {
    const key = String(row[colIdx] ?? '—')
    counter.set(key, (counter.get(key) || 0) + 1)
  }
  const cats = [...counter.keys()]
  const vals = cats.map((key) => counter.get(key) || 0)
  return { cats, vals, name: props.columns[colIdx] || '数量' }
}

function buildSeriesData() {
  const valueCol = findBestMetricColumn()
  if (valueCol >= 0) {
    const catCol = findBestCategoryColumn(valueCol)
    if (catCol >= 0) {
      return {
        cats: props.rows.map((row) => String(row[catCol] ?? '')),
        vals: props.rows.map((row) => Number(row[valueCol]) || 0),
        name: props.columns[valueCol] || 'value',
        mode: 'numeric' as const,
        catCol,
        valueCol,
      }
    }
  }

  const aggCol = findBestCategoryColumn()
  if (aggCol < 0) {
    return null
  }
  const aggregated = aggregateCategory(aggCol)
  return {
    ...aggregated,
    mode: 'count' as const,
    catCol: aggCol,
    valueCol: -1,
  }
}

function buildOption(): echarts.EChartsOption | null {
  const { columns, rows, chartType } = props
  if (!columns.length || !rows.length || chartType === 'table') return null

  const series = buildSeriesData()
  if (!series) {
    chartHint.value = '当前结果没有适合绘图的字段，请使用「表格」查看。'
    return null
  }

  if (chartType === 'line') {
    if (series.mode !== 'numeric') {
      chartHint.value = '折线图需要数值列。当前为文本/状态类数据，请改用「柱状图」「饼图」或「表格」。'
      return null
    }
    const dateCol = findDateColumn(series.valueCol)
    if (dateCol < 0) {
      chartHint.value = '折线图适合「日期 + 数值」数据。当前建议改用「柱状图」或「表格」。'
      return null
    }
    chartHint.value = ''
    const sorted = [...rows].sort((a, b) => String(a[dateCol]).localeCompare(String(b[dateCol])))
    return {
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: sorted.map((row) => String(row[dateCol] ?? '')) },
      yAxis: { type: 'value' },
      series: [{
        type: 'line',
        data: sorted.map((row) => Number(row[series.valueCol]) || 0),
        name: columns[series.valueCol] || 'value',
        smooth: true,
      }],
    }
  }

  chartHint.value = ''

  const { cats, vals, name } = series
  const yName = series.mode === 'count' ? '数量' : name

  if (chartType === 'pie') {
    return {
      tooltip: { trigger: 'item' },
      series: [{
        type: 'pie',
        radius: '55%',
        data: cats.map((c, i) => ({ name: c, value: vals[i] })),
      }],
    }
  }
  return {
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: cats, axisLabel: { rotate: cats.length > 6 ? 30 : 0 } },
    yAxis: { type: 'value', name: yName },
    series: [{ type: 'bar', data: vals, name: yName, barMaxWidth: 48 }],
  }
}

function render() {
  chartHint.value = ''
  if (!chartRef.value) return
  const opt = buildOption()
  if (!opt) {
    chart?.clear()
    return
  }
  if (!chart) {
    ensureProChartTheme()
    chart = echarts.init(chartRef.value, getProChartTheme())
  }
  chart.setOption(opt, true)
  chart.resize()
}

watch(() => [props.chartType, props.columns, props.rows], () => nextTick(render), { deep: true })
onMounted(() => nextTick(render))
onBeforeUnmount(() => {
  chart?.dispose()
  chart = null
})
</script>

<style scoped>
.nl2sql-chart-wrap {
  margin-top: 12px;
}
.chart-hint {
  margin-bottom: 8px;
}
.nl2sql-chart {
  width: 100%;
  height: 320px;
}
</style>
