import { api } from './request'
import type { ApiResponse, PaginatedData } from '@/types/api'
import type { OperationLog } from '@/types/log'

export interface LogStats {
  scoped?: boolean
}

export const logApi = {
  stats(): Promise<ApiResponse<LogStats>> {
    return api.get('/log/stats')
  },
  list(params?: any): Promise<ApiResponse<PaginatedData<OperationLog>>> {
    return api.get('/log', params)
  },
  detail(id: number): Promise<ApiResponse<OperationLog>> {
    return api.get(`/log/${id}`)
  },
  clear(): Promise<ApiResponse<void>> {
    return api.delete('/log/clear')
  },
  export(params?: any): Promise<void> {
    return api.download('/log/export', params, '操作日志.xlsx')
  },
}
