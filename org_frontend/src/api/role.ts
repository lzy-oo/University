import { api } from './request'
import type { ApiResponse, PaginatedData } from '@/types/api'
import type { Role, RoleForm, RoleStats } from '@/types/role'

export const roleApi = {
  list(params?: any): Promise<ApiResponse<PaginatedData<Role>>> {
    return api.get('/role', params)
  },
  all(): Promise<ApiResponse<Role[]>> {
    return api.get('/role/all')
  },
  detail(id: number): Promise<ApiResponse<Role>> {
    return api.get(`/role/${id}`)
  },
  create(data: RoleForm): Promise<ApiResponse<void>> {
    return api.post('/role', data)
  },
  update(id: number, data: Partial<RoleForm>): Promise<ApiResponse<void>> {
    return api.put(`/role/${id}`, data)
  },
  remove(id: number): Promise<ApiResponse<void>> {
    return api.delete(`/role/${id}`)
  },
  batchDelete(ids: number[]): Promise<ApiResponse<void>> {
    return api.post('/role/batch', { ids })
  },
  updateStatus(id: number, status: number): Promise<ApiResponse<void>> {
    return api.put(`/role/${id}/status`, { status })
  },
  getMenus(id: number): Promise<ApiResponse<{ menuIds: number[] }>> {
    return api.get(`/role/${id}/menus`)
  },
  assignMenus(id: number, menuIds: number[]): Promise<ApiResponse<void>> {
    return api.put(`/role/${id}/menus`, { menuIds })
  },
  getUsers(id: number): Promise<ApiResponse<{ userIds: number[] }>> {
    return api.get(`/role/${id}/users`)
  },
  assignUsers(id: number, userIds: number[]): Promise<ApiResponse<void>> {
    return api.put(`/role/${id}/users`, { userIds })
  },
  getPermissions(id: number): Promise<ApiResponse<{ permissionIds: number[] }>> {
    return api.get(`/role/${id}/permissions`)
  },
  assignPermissions(id: number, permissionIds: number[]): Promise<ApiResponse<void>> {
    return api.put(`/role/${id}/permissions`, { permissionIds })
  },
  updateSort(id: number, sortOrder: number): Promise<ApiResponse<void>> {
    return api.put(`/role/${id}/sort`, { sortOrder })
  },
  batchSort(sortData: { id: number; sortOrder: number }[]): Promise<ApiResponse<void>> {
    return api.post('/role/batch-sort', sortData)
  },
  stats(): Promise<ApiResponse<RoleStats>> {
    return api.get('/role/stats')
  },
}
