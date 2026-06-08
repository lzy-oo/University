import { api } from './request'
import type { ApiResponse, PaginatedData } from '@/types/api'
import type { DictType, DictData, DictTypeForm, DictDataForm, DictStats, DictOption } from '@/types/dict'

export const dictTypeApi = {
  list(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<DictType>>> {
    return api.get('/dict-type', params)
  },
  all(): Promise<ApiResponse<DictType[]>> {
    return api.get('/dict-type/all')
  },
  stats(): Promise<ApiResponse<DictStats>> {
    return api.get('/dict-type/stats')
  },
  create(data: DictTypeForm): Promise<ApiResponse<DictType>> {
    return api.post('/dict-type', data)
  },
  update(id: number, data: Partial<DictTypeForm>): Promise<ApiResponse<DictType>> {
    return api.put(`/dict-type/${id}`, data)
  },
  remove(id: number): Promise<ApiResponse<void>> {
    return api.delete(`/dict-type/${id}`)
  },
  batchDelete(ids: number[]): Promise<ApiResponse<void>> {
    return api.post('/dict-type/batch', { ids })
  },
}

export const dictDataApi = {
  list(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<DictData>>> {
    return api.get('/dict-data', params)
  },
  byType(type: string): Promise<ApiResponse<DictOption[]>> {
    return api.get('/dict-data/by-type', { type })
  },
  create(data: DictDataForm): Promise<ApiResponse<DictData>> {
    return api.post('/dict-data', data)
  },
  update(id: number, data: Partial<DictDataForm>): Promise<ApiResponse<DictData>> {
    return api.put(`/dict-data/${id}`, data)
  },
  remove(id: number): Promise<ApiResponse<void>> {
    return api.delete(`/dict-data/${id}`)
  },
  batchDelete(ids: number[]): Promise<ApiResponse<void>> {
    return api.post('/dict-data/batch', { ids })
  },
}
