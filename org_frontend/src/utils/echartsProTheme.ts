import * as echarts from 'echarts'

let registered = false

const CHART_COLORS = ['#1677ff', '#52c41a', '#faad14', '#ff4d4f', '#722ed1', '#13c2c2', '#eb2f96', '#2f54eb']

/** 与整站主色一致的 ECharts 主题（浅/深） */
export function ensureProChartTheme() {
  if (registered) return
  echarts.registerTheme('org-pro', {
    color: CHART_COLORS,
    backgroundColor: 'transparent',
    textStyle: { fontFamily: 'inherit', color: '#595959' },
    title: { textStyle: { color: '#262626' }, subtextStyle: { color: '#8c8c8c' } },
    line: { lineStyle: { width: 2 }, symbolSize: 7, smooth: true },
    bar: { itemStyle: { borderRadius: [6, 6, 0, 0] } },
    pie: { itemStyle: { borderColor: '#fff', borderWidth: 2 } },
  })
  echarts.registerTheme('org-pro-dark', {
    color: CHART_COLORS,
    backgroundColor: 'transparent',
    textStyle: { fontFamily: 'inherit', color: 'rgba(255,255,255,0.65)' },
    title: { textStyle: { color: 'rgba(255,255,255,0.88)' }, subtextStyle: { color: 'rgba(255,255,255,0.45)' } },
    line: { lineStyle: { width: 2 }, symbolSize: 7, smooth: true },
    bar: { itemStyle: { borderRadius: [6, 6, 0, 0] } },
    pie: { itemStyle: { borderColor: '#1f1f1f', borderWidth: 2 } },
  })
  registered = true
}

export function getProChartTheme() {
  return document.documentElement.classList.contains('dark') ? 'org-pro-dark' : 'org-pro'
}

/** @deprecated 使用 getProChartTheme() */
export const PRO_CHART_THEME = 'org-pro'
