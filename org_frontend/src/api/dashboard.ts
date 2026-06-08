import { api } from './request'
import type { ApiResponse } from '@/types/api'

export type ActivityPeriod = 'week' | 'month' | 'recent'

export interface DashboardTrends {
  user: number
  role: number
  menu: number
  dept: number
}

export interface ChartSeries {
  labels: string[]
  values: number[]
}

export interface RoleDistItem {
  name: string
  value: number
}

export interface DashboardRecentLog {
  id: number
  title: string
  module: string
  operation: string
  username: string
  createTime: string
  status: number
}

export interface DashboardSystem {
  service: string
  database: string
  cache: string
  apiLatencyMs: number
  cpuPercent: number
  memoryPercent: number
  serverTime: string
}

export interface NodeMatrixItem {
  key: string
  label: string
  sub: string
  status: string
  statusText: string
}

export interface DashboardOverview {
  scoped?: boolean
  userCount: number
  roleCount: number
  menuCount: number
  deptCount: number
  onlineUserCount: number
  todayLoginCount: number
  weekOperationCount: number
  monthOperationCount: number
  todayLogCount: number
  trends: DashboardTrends
  activity: ChartSeries
  loginTrend7d: ChartSeries
  loginHourly24h: ChartSeries
  modulePie: RoleDistItem[]
  loginVsOperation: {
    labels: string[]
    loginValues: number[]
    operationValues: number[]
  }
  nodeMatrix: NodeMatrixItem[]
  roleDistribution: RoleDistItem[]
  recentLogs: DashboardRecentLog[]
  system: DashboardSystem
}

export const dashboardApi = {
  overview(period: ActivityPeriod = 'week'): Promise<ApiResponse<DashboardOverview>> {
    return api.get('/user/dashboard-stats', { period })
  },
}
