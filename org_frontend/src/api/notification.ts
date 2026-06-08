import { api } from './request'
import type { ApiResponse } from '@/types/api'

export interface NotificationItem {
  id: number
  title: string
  content: string
  notifyType: number
  isRead: boolean
  createTime: string
}

export const notificationApi = {
  list(): Promise<ApiResponse<{ records: NotificationItem[]; unread: number }>> {
    return api.get('/notification')
  },
  unreadCount(): Promise<ApiResponse<{ count: number }>> {
    return api.get('/notification/unread-count')
  },
  markRead(id: number): Promise<ApiResponse<void>> {
    return api.put(`/notification/${id}/read`)
  },
  readAll(): Promise<ApiResponse<void>> {
    return api.put('/notification/read-all')
  },
}
