import { api } from './request'
import type { ApiResponse, PaginatedData } from '@/types/api'
import type { Permission, PermissionForm } from '@/types/permission'

export const permissionApi = {
  list(params?: any): Promise<ApiResponse<PaginatedData<Permission>>> {
    return api.get('/permission', params)
  },
  manageTree(params?: {
    search?: string
    permissionType?: number | string
    status?: number | string
  }): Promise<ApiResponse<Permission[]>> {
    return api.get('/permission/manage-tree', params)
  },
  flatList(): Promise<ApiResponse<Permission[]>> {
    return api.get('/permission/flat-list')
  },
  detail(id: number): Promise<ApiResponse<Permission>> {
    return api.get(`/permission/${id}`)
  },
  create(data: PermissionForm): Promise<ApiResponse<void>> {
    return api.post('/permission', data)
  },
  update(id: number, data: Partial<PermissionForm>): Promise<ApiResponse<void>> {
    return api.put(`/permission/${id}`, data)
  },
  remove(id: number): Promise<ApiResponse<void>> {
    return api.delete(`/permission/${id}`)
  },
  getMenus(id: number): Promise<ApiResponse<{ menuIds: number[] }>> {
    return api.get(`/permission/${id}/menus`)
  },
  assignMenus(id: number, menuIds: number[]): Promise<ApiResponse<void>> {
    return api.put(`/permission/${id}/menus`, { menuIds })
  },
  updateStatus(id: number, status: number): Promise<ApiResponse<void>> {
    return api.put(`/permission/${id}/status`, { status })
  },
  updateSort(id: number, sortOrder: number): Promise<ApiResponse<void>> {
    return api.put(`/permission/${id}/sort`, { sortOrder })
  },
  batchSort(sortData: { id: number; sortOrder: number }[]): Promise<ApiResponse<void>> {
    return api.post('/permission/batch-sort', sortData)
  },
}
