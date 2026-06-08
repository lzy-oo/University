import { api } from './request'
import type { ApiResponse } from '@/types/api'
import type {
  Department,
  DeptForm,
  DeptStats,
  DeptMember,
  DeptAdmin,
  DeptMemberCandidate,
  DeptJoinRequest,
} from '@/types/department'

export const departmentApi = {
  tree(params?: { all?: number; search?: string }): Promise<ApiResponse<Department[]>> {
    return api.get('/department/tree', params)
  },
  options(): Promise<ApiResponse<Department[]>> {
    return api.get('/department/options')
  },
  stats(): Promise<ApiResponse<DeptStats>> {
    return api.get('/department/stats')
  },
  users(id: number): Promise<ApiResponse<DeptMember[]>> {
    return api.get(`/department/${id}/users`)
  },
  unassignedUsers(): Promise<ApiResponse<DeptMember[]>> {
    return api.get('/department/unassigned-users')
  },
  memberCandidates(id: number): Promise<ApiResponse<DeptMemberCandidate[]>> {
    return api.get(`/department/${id}/member-candidates`)
  },
  assignMembers(id: number, userIds: number[]): Promise<ApiResponse<void>> {
    return api.put(`/department/${id}/members`, { userIds })
  },
  removeMember(id: number, userId: number): Promise<ApiResponse<void>> {
    return api.delete(`/department/${id}/members/${userId}`)
  },
  admins(id: number): Promise<ApiResponse<DeptAdmin[]>> {
    return api.get(`/department/${id}/admins`)
  },
  updateAdmins(id: number, userIds: number[]): Promise<ApiResponse<void>> {
    return api.put(`/department/${id}/admins`, { userIds })
  },
  joinRequests(id: number, status?: number): Promise<ApiResponse<DeptJoinRequest[]>> {
    return api.get(`/department/${id}/join-requests`, status !== undefined ? { status } : undefined)
  },
  joinOptions(): Promise<ApiResponse<DeptJoinOption[]>> {
    return api.get('/department/join-options')
  },
  myJoinRequests(): Promise<ApiResponse<DeptJoinRequest[]>> {
    return api.get('/department/my-join-requests')
  },
  applyJoin(departmentId: number, reason?: string): Promise<ApiResponse<DeptJoinRequest>> {
    return api.post('/department/join-requests', { departmentId, reason })
  },
  approveJoinRequest(id: number, remark?: string): Promise<ApiResponse<void>> {
    return api.put(`/department/join-requests/${id}/approve`, { remark })
  },
  rejectJoinRequest(id: number, remark?: string): Promise<ApiResponse<void>> {
    return api.put(`/department/join-requests/${id}/reject`, { remark })
  },
  leaderCandidates(params: { deptId?: number; parentId?: number }): Promise<ApiResponse<import('@/types/department').DeptLeaderCandidate[]>> {
    return api.get('/department/leader-candidates', params)
  },
  detail(id: number): Promise<ApiResponse<Department>> {
    return api.get(`/department/${id}`)
  },
  create(data: DeptForm): Promise<ApiResponse<void>> {
    return api.post('/department', data)
  },
  update(id: number, data: Partial<DeptForm>): Promise<ApiResponse<void>> {
    return api.put(`/department/${id}`, data)
  },
  remove(id: number): Promise<ApiResponse<void>> {
    return api.delete(`/department/${id}`)
  },
  updateStatus(id: number, status: number): Promise<ApiResponse<void>> {
    return api.put(`/department/${id}/status`, { status })
  },
  updateSort(id: number, sortOrder: number): Promise<ApiResponse<void>> {
    return api.put(`/department/${id}/sort`, { sortOrder })
  },
  batchSort(sortData: { id: number; sortOrder: number }[]): Promise<ApiResponse<void>> {
    return api.post('/department/batch-sort', sortData)
  },
}
