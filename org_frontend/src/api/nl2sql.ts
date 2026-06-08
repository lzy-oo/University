import { api } from './request'
import type { ApiResponse, PaginatedData } from '@/types/api'
import type {
  Nl2sqlDatasource,
  Nl2sqlDatasourceForm,
  Nl2sqlExecuteResult,
  Nl2sqlHistory,
  Nl2sqlModel,
  Nl2sqlModelForm,
} from '@/types/nl2sql'

export const nl2sqlApi = {
  model: {
    list(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<Nl2sqlModel>>> {
      return api.get('/nl2sql/model', params)
    },
    create(data: Nl2sqlModelForm): Promise<ApiResponse<Nl2sqlModel>> {
      return api.post('/nl2sql/model', data)
    },
    update(id: number, data: Partial<Nl2sqlModelForm>): Promise<ApiResponse<Nl2sqlModel>> {
      return api.put(`/nl2sql/model/${id}`, data)
    },
    remove(id: number): Promise<ApiResponse<void>> {
      return api.delete(`/nl2sql/model/${id}`)
    },
    test(id: number): Promise<ApiResponse<{ ok: boolean }>> {
      return api.post(`/nl2sql/model/${id}/test`)
    },
    setDefault(id: number): Promise<ApiResponse<void>> {
      return api.put(`/nl2sql/model/${id}/set-default`)
    },
    all(): Promise<ApiResponse<Nl2sqlModel[]>> {
      return api.get('/nl2sql/model', { page: 1, pageSize: 100, status: 1 })
    },
  },
  datasource: {
    list(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<Nl2sqlDatasource>>> {
      return api.get('/nl2sql/datasource', params)
    },
    create(data: Nl2sqlDatasourceForm): Promise<ApiResponse<Nl2sqlDatasource>> {
      return api.post('/nl2sql/datasource', data)
    },
    update(id: number, data: Partial<Nl2sqlDatasourceForm>): Promise<ApiResponse<Nl2sqlDatasource>> {
      return api.put(`/nl2sql/datasource/${id}`, data)
    },
    remove(id: number): Promise<ApiResponse<void>> {
      return api.delete(`/nl2sql/datasource/${id}`)
    },
    test(id: number): Promise<ApiResponse<{ ok: boolean }>> {
      return api.post(`/nl2sql/datasource/${id}/test`)
    },
    all(): Promise<ApiResponse<Nl2sqlDatasource[]>> {
      return api.get('/nl2sql/datasource', { page: 1, pageSize: 100, status: 1 })
    },
    tables(id: number): Promise<ApiResponse<string[]>> {
      return api.get(`/nl2sql/datasource/${id}/tables`)
    },
  },
  query: {
    execute(data: {
      datasourceId: number
      modelId: number
      question: string
      chartType: string
    }): Promise<ApiResponse<Nl2sqlExecuteResult>> {
      return api.post('/nl2sql/query/execute', data)
    },
  },
  history: {
    list(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<Nl2sqlHistory>>> {
      return api.get('/nl2sql/history', params)
    },
    favorite(id: number, isFavorite: boolean): Promise<ApiResponse<{ isFavorite: boolean }>> {
      return api.put(`/nl2sql/history/${id}/favorite`, { isFavorite })
    },
    exportJson(id: number): Promise<void> {
      return api.download(`/nl2sql/history/${id}/export`, { fileType: 'json' }, `nl2sql_${id}.json`)
    },
    exportExcel(id: number): Promise<void> {
      return api.download(`/nl2sql/history/${id}/export`, { fileType: 'xlsx' }, `nl2sql_${id}.xlsx`)
    },
    exportMarkdown(id: number): Promise<void> {
      return api.download(`/nl2sql/history/${id}/export`, { fileType: 'markdown' }, `nl2sql_${id}.md`)
    },
  },
}
