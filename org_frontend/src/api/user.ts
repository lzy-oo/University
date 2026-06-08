import { api } from './request'
import type { ApiResponse, PaginatedData } from '@/types/api'
import type { User, UserCreateForm, LoginForm, LoginResult, UserProfile, UserStats } from '@/types/user'
import type { OperationLog } from '@/types/log'
import type { ImportResult } from '@/types/api'

export const userApi = {
  login(data: LoginForm): Promise<ApiResponse<LoginResult>> {
    return api.post('/user/login', data)
  },
  register(data: any): Promise<ApiResponse<User>> {
    return api.post('/user/register', data)
  },
  refreshToken(refreshToken: string): Promise<ApiResponse<{ accessToken: string }>> {
    return api.post('/user/refresh-token', { refreshToken })
  },
  list(params?: any): Promise<ApiResponse<PaginatedData<User>>> {
    return api.get('/user', params)
  },
  detail(id: number): Promise<ApiResponse<User>> {
    return api.get(`/user/${id}`)
  },
  create(data: UserCreateForm): Promise<ApiResponse<User>> {
    return api.post('/user', data)
  },
  update(id: number, data: Partial<UserCreateForm>): Promise<ApiResponse<User>> {
    return api.put(`/user/${id}`, data)
  },
  remove(id: number): Promise<ApiResponse<void>> {
    return api.delete(`/user/${id}`)
  },
  batchDelete(ids: number[]): Promise<ApiResponse<void>> {
    return api.post('/user/batch', { ids })
  },
  updateStatus(id: number, status: number): Promise<ApiResponse<void>> {
    return api.put(`/user/${id}/status`, { status })
  },
  resetPassword(userId: number): Promise<ApiResponse<void>> {
    return api.put('/user/reset-password', { userId })
  },
  updatePassword(data: { oldPassword: string; newPassword: string }): Promise<ApiResponse<void>> {
    return api.put('/user/update-password', data)
  },
  forceChangePassword(data: { newPassword: string }): Promise<ApiResponse<void>> {
    return api.put('/user/force-change-password', data)
  },
  getProfile(): Promise<ApiResponse<UserProfile>> {
    return api.get('/user/profile')
  },
  profileLogs(): Promise<ApiResponse<OperationLog[]>> {
    return api.get('/user/profile-logs')
  },
  updateProfile(data: any): Promise<ApiResponse<void>> {
    return api.put('/user/profile', data)
  },
  uploadAvatar(file: File): Promise<ApiResponse<{ url: string }>> {
    return api.upload('/user/upload-avatar', file)
  },
  removeAvatar(): Promise<ApiResponse<{ url: string }>> {
    return api.delete('/user/upload-avatar')
  },
  export(params?: any): Promise<void> {
    return api.download('/user/export', params, '用户数据.xlsx')
  },
  downloadImportTemplate(): Promise<void> {
    return api.download('/user/import-template', undefined, '用户导入模板.xlsx')
  },
  importUsers(file: File, mode: 'upsert' | 'create' = 'upsert'): Promise<ApiResponse<ImportResult>> {
    return api.upload(`/user/import-users?mode=${mode}`, file)
  },
  downloadImportErrorReport(errors: ImportResult['errors']): Promise<void> {
    return api.postDownload('/user/import-error-report', { errors }, '用户导入错误报告.xlsx')
  },
  stats(): Promise<ApiResponse<UserStats>> {
    return api.get('/user/stats')
  },
}
