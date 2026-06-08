import { api } from './request'
import type { ApiResponse } from '@/types/api'
import type { Menu, MenuForm, MenuOption } from '@/types/menu'

export const menuApi = {
  tree(params?: { all?: number }): Promise<ApiResponse<Menu[]>> {
    return api.get('/menu/tree', params)
  },
  /** 菜单管理页：始终包含已隐藏菜单 */
  manageTree(): Promise<ApiResponse<Menu[]>> {
    return api.get('/menu/manage-tree')
  },
  options(): Promise<ApiResponse<MenuOption[]>> {
    return api.get('/menu/options')
  },
  detail(id: number): Promise<ApiResponse<Menu>> {
    return api.get(`/menu/${id}`)
  },
  create(data: MenuForm): Promise<ApiResponse<void>> {
    return api.post('/menu', data)
  },
  update(id: number, data: Partial<MenuForm>): Promise<ApiResponse<void>> {
    return api.put(`/menu/${id}`, data)
  },
  remove(id: number): Promise<ApiResponse<void>> {
    return api.delete(`/menu/${id}`)
  },
  updateStatus(id: number, status: number): Promise<ApiResponse<void>> {
    return api.put(`/menu/${id}/status`, { status })
  },
  updateVisible(id: number, visible: number): Promise<ApiResponse<void>> {
    return api.put(`/menu/${id}/visible`, { visible })
  },
  updateSort(id: number, sortOrder: number): Promise<ApiResponse<void>> {
    return api.put(`/menu/${id}/sort`, { sortOrder })
  },
  batchSort(sortData: { id: number; sortOrder: number }[]): Promise<ApiResponse<void>> {
    return api.post('/menu/batch-sort', sortData)
  },
}
