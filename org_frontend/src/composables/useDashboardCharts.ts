import type { EChartsOption } from 'echarts'

type ChartPalette = {
  axis: string
  split: string
  label: string
  title: string
  sub: string
  colors: string[]
  tooltipBg: string
  tooltipBorder: string
  tooltipText: string
  pieBorder: string
  empty: string
  areaTop: string
  areaBottom: string
}

const LIGHT: ChartPalette = {
  axis: '#dcdfe6',
  split: '#ebeef5',
  label: '#606266',
  title: '#303133',
  sub: '#909399',
  colors: ['#1677ff', '#52c41a', '#faad14', '#ff4d4f', '#722ed1', '#13c2c2'],
  tooltipBg: '#fff',
  tooltipBorder: '#e4e7ed',
  tooltipText: '#303133',
  pieBorder: '#fff',
  empty: '#e4e7ed',
  areaTop: 'rgba(22, 119, 255, 0.25)',
  areaBottom: 'rgba(22, 119, 255, 0.02)',
}

const DARK: ChartPalette = {
  axis: '#434343',
  split: '#303030',
  label: 'rgba(255, 255, 255, 0.65)',
  title: 'rgba(255, 255, 255, 0.88)',
  sub: 'rgba(255, 255, 255, 0.45)',
  colors: ['#1677ff', '#52c41a', '#faad14', '#ff4d4f', '#722ed1', '#13c2c2'],
  tooltipBg: '#1f1f1f',
  tooltipBorder: '#434343',
  tooltipText: '#e8e8e8',
  pieBorder: '#1f1f1f',
  empty: '#434343',
  areaTop: 'rgba(22, 119, 255, 0.35)',
  areaBottom: 'rgba(22, 119, 255, 0.04)',
}

export function isChartDarkMode() {
  return typeof document !== 'undefined' && document.documentElement.classList.contains('dark')
}

function palette(): ChartPalette {
  return isChartDarkMode() ? DARK : LIGHT
}

function axisTooltip(): EChartsOption['tooltip'] {
  const p = palette()
  return {
    trigger: 'axis',
    backgroundColor: p.tooltipBg,
    borderColor: p.tooltipBorder,
    textStyle: { color: p.tooltipText, fontSize: 13 },
    extraCssText: isChartDarkMode()
      ? 'box-shadow: 0 4px 12px rgba(0,0,0,0.45);'
      : 'box-shadow: 0 4px 12px rgba(0,0,0,0.1);',
  }
}

function axisLabel() {
  const p = palette()
  return { color: p.label, fontSize: 12 }
}

function valueAxis(maxHint?: number) {
  const p = palette()
  return {
    type: 'value' as const,
    min: 0,
    max: maxHint,
    minInterval: 1,
    splitLine: { lineStyle: { color: p.split } },
    axisLabel: axisLabel(),
    axisLine: { show: false },
  }
}

function categoryAxis(data: string[]) {
  const p = palette()
  return {
    type: 'category' as const,
    data,
    axisLine: { lineStyle: { color: p.axis } },
    axisLabel: axisLabel(),
    axisTick: { alignWithLabel: true },
  }
}

export function barOption(labels: string[], values: number[], name = ''): EChartsOption {
  const p = palette()
  const maxVal = Math.max(...values, 0)
  return {
    color: p.colors,
    grid: { left: 48, right: 24, top: 36, bottom: 32 },
    tooltip: axisTooltip(),
    xAxis: categoryAxis(labels),
    yAxis: valueAxis(maxVal > 0 ? undefined : 5),
    series: [{
      name,
      type: 'bar',
      data: values.map((v, i) => ({
        value: v,
        itemStyle: {
          color: p.colors[i % p.colors.length],
          borderRadius: [6, 6, 0, 0],
        },
      })),
      barMaxWidth: 40,
    }],
  }
}

export function lineOption(labels: string[], values: number[], name = ''): EChartsOption {
  const p = palette()
  const maxVal = Math.max(...values, 0)
  return {
    color: p.colors,
    grid: { left: 48, right: 24, top: 36, bottom: 32 },
    tooltip: axisTooltip(),
    xAxis: categoryAxis(labels),
    yAxis: valueAxis(maxVal > 0 ? undefined : 5),
    series: [{
      name,
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      data: values,
      lineStyle: { color: '#1677ff', width: 3 },
      itemStyle: { color: '#1677ff' },
      areaStyle: {
        color: {
          type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: p.areaTop },
            { offset: 1, color: p.areaBottom },
          ],
        },
      },
    }],
  }
}

export function pieOption(data: { name: string; value: number }[], centerLabel?: string): EChartsOption {
  const p = palette()
  const list = data.length ? data : []
  const compactLegend = Boolean(centerLabel) || list.length > 4
  const pieCenter: [string, string] = compactLegend ? ['28%', '50%'] : ['36%', '50%']
  const pieRadius = list.length
    ? (compactLegend ? ['36%', '52%'] : ['42%', '62%'])
    : ['50%', '62%']

  return {
    color: p.colors,
    tooltip: {
      trigger: 'item',
      formatter: list.length ? '{b}: {c} ({d}%)' : '暂无记录',
      backgroundColor: p.tooltipBg,
      borderColor: p.tooltipBorder,
      textStyle: { color: p.tooltipText },
    },
    legend: list.length ? {
      type: list.length > 6 ? 'scroll' : 'plain',
      orient: 'vertical',
      left: compactLegend ? '56%' : 'auto',
      right: compactLegend ? undefined : 12,
      top: 'middle',
      itemGap: 10,
      itemWidth: 10,
      itemHeight: 10,
      pageIconSize: 10,
      pageTextStyle: { color: p.label },
      textStyle: {
        color: p.label,
        fontSize: 11,
        width: compactLegend ? 120 : undefined,
        overflow: 'truncate',
      },
    } : { show: false },
    series: [{
      type: 'pie',
      radius: pieRadius,
      center: pieCenter,
      label: centerLabel && list.length
        ? {
            show: true,
            position: 'center',
            formatter: `{n|${centerLabel}}\n{s|角色}`,
            rich: {
              n: { fontSize: 24, fontWeight: 700, color: p.title, lineHeight: 32 },
              s: { fontSize: 12, color: p.sub, lineHeight: 18 },
            },
          }
        : { show: false },
      labelLine: { show: false },
      emphasis: {
        label: { show: centerLabel ? false : true, fontSize: 13, fontWeight: 600, color: p.title },
        scale: true,
        scaleSize: 4,
      },
      data: list.length ? list : [{ name: '暂无记录', value: 1, itemStyle: { color: p.empty } }],
      itemStyle: { borderColor: p.pieBorder, borderWidth: 2 },
    }],
    graphic: list.length ? undefined : [{
      type: 'text',
      left: 'center',
      top: 'middle',
      style: { text: '暂无记录', fill: p.sub, fontSize: 14 },
    }],
  }
}

export function dualLineOption(
  labels: string[],
  loginValues: number[],
  operationValues: number[],
): EChartsOption {
  const p = palette()
  const maxVal = Math.max(...loginValues, ...operationValues, 0)
  return {
    color: ['#1677ff', '#722ed1'],
    grid: { left: 48, right: 24, top: 48, bottom: 32 },
    tooltip: axisTooltip(),
    legend: { top: 8, textStyle: { color: p.label, fontSize: 12 } },
    xAxis: categoryAxis(labels),
    yAxis: valueAxis(maxVal > 0 ? undefined : 5),
    series: [
      {
        name: '登录',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 7,
        data: loginValues,
        lineStyle: { width: 2.5 },
        itemStyle: { color: '#1677ff' },
      },
      {
        name: '操作',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 7,
        data: operationValues,
        lineStyle: { width: 2.5 },
        itemStyle: { color: '#722ed1' },
      },
    ],
  }
}
