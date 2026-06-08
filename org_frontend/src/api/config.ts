import { api } from './request'
import type { ApiResponse, PaginatedData } from '@/types/api'
import type { SysConfig, ConfigForm, ConfigStats } from '@/types/config'

export interface SiteBranding {
  siteName: string
  siteLogo: string
  footerText: string
}

export const configApi = {
  publicBranding(): Promise<ApiResponse<SiteBranding>> {
    return api.get('/config/public-branding')
  },
  uploadLogo(file: File): Promise<ApiResponse<{ url: string }>> {
    return api.upload('/config/upload-logo', file)
  },
  removeLogo(): Promise<ApiResponse<{ url: string }>> {
    return api.delete('/config/upload-logo')
  },
  list(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<SysConfig>>> {
    return api.get('/config', params)
  },
  detail(id: number): Promise<ApiResponse<SysConfig>> {
    return api.get(`/config/${id}`)
  },
  stats(): Promise<ApiResponse<ConfigStats>> {
    return api.get('/config/stats')
  },
  getByKey(key: string): Promise<ApiResponse<SysConfig>> {
    return api.get('/config/by-key', { key })
  },
  create(data: ConfigForm): Promise<ApiResponse<SysConfig>> {
    return api.post('/config', data)
  },
  update(id: number, data: Partial<ConfigForm>): Promise<ApiResponse<SysConfig>> {
    return api.put(`/config/${id}`, data)
  },
  remove(id: number): Promise<ApiResponse<void>> {
    return api.delete(`/config/${id}`)
  },
  batchDelete(ids: number[]): Promise<ApiResponse<void>> {
    return api.post('/config/batch', { ids })
  },
  updateSort(id: number, sortOrder: number): Promise<ApiResponse<void>> {
    return api.put(`/config/${id}/sort`, { sortOrder })
  },
  batchSort(sortData: { id: number; sortOrder: number }[]): Promise<ApiResponse<void>> {
    return api.post('/config/batch-sort', sortData)
  },
}
