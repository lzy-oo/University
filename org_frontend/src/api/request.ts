import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/store/auth'
import router from '@/router'
import { keysToCamel, keysToSnake } from '@/utils/case'

const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

service.interceptors.request.use((config) => {
  const authStore = useAuthStore()
  if (authStore.token) {
    config.headers.Authorization = `Bearer ${authStore.token}`
  }
  if (config.data && !(config.data instanceof FormData)) {
    config.data = keysToSnake(config.data)
  }
  return config
})

service.interceptors.response.use(
  (response) => {
    if (response.config.responseType === 'blob') {
      return response
    }
    const res = response.data
    if (res.code !== 200) {
      ElMessage.error(res.message || '请求失败')
      return Promise.reject(new Error(res.message))
    }
    if (res.data !== undefined) {
      res.data = keysToCamel(res.data)
    }
    return res
  },
  (error) => {
    if (error.response?.status === 401) {
      const authStore = useAuthStore()
      authStore.logout()
      router.push('/login')
      ElMessage.error('登录已过期，请重新登录')
    } else if (error.response?.status === 403) {
      ElMessage.error('无权限访问')
      import('@/store/auth').then(({ useAuthStore }) => {
        const authStore = useAuthStore()
        if (authStore.token) {
          authStore.fetchUserInfo().catch(() => {})
        }
      })
    } else if (error.response?.status === 405) {
      ElMessage.error('接口方法不允许，请重启后端服务后重试')
    } else {
      const raw = error.response?.data?.message
      const msg = typeof raw === 'string' ? raw : (error.message || '网络错误')
      ElMessage.error(msg)
    }
    return Promise.reject(error)
  }
)

function ensureTrailingSlash(url: string): string {
  if (url.includes('?')) return url
  return url.endsWith('/') ? url : url + '/'
}

export const api = {
  get<T = any>(url: string, params?: any): Promise<T> {
    return service.get(ensureTrailingSlash(url), { params })
  },
  post<T = any>(url: string, data?: any): Promise<T> {
    return service.post(ensureTrailingSlash(url), data)
  },
  put<T = any>(url: string, data?: any): Promise<T> {
    return service.put(ensureTrailingSlash(url), data)
  },
  delete<T = any>(url: string): Promise<T> {
    return service.delete(ensureTrailingSlash(url))
  },
  upload<T = any>(url: string, file: File, key = 'file'): Promise<T> {
    const formData = new FormData()
    formData.append(key, file)
    return service.post(ensureTrailingSlash(url), formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  download(url: string, params?: any, filename?: string): Promise<void> {
    return service.get(ensureTrailingSlash(url), { params, responseType: 'blob' }).then(async (res) => {
      const blob = res.data as Blob
      const contentType = (res.headers['content-type'] as string) || ''
      if (contentType.includes('application/json')) {
        const text = await blob.text()
        try {
          const json = JSON.parse(text)
          ElMessage.error(json.message || '导出失败')
        } catch {
          ElMessage.error('导出失败')
        }
        return Promise.reject(new Error('export failed'))
      }
      let name = filename || 'download.xlsx'
      const disposition = res.headers['content-disposition'] as string | undefined
      if (disposition) {
        const utfMatch = /filename\*=UTF-8''([^;]+)/i.exec(disposition)
        const plainMatch = /filename="?([^";]+)"?/i.exec(disposition)
        if (utfMatch?.[1]) name = decodeURIComponent(utfMatch[1])
        else if (plainMatch?.[1]) name = plainMatch[1]
      }
      const link = document.createElement('a')
      link.href = URL.createObjectURL(blob)
      link.download = name
      link.click()
      URL.revokeObjectURL(link.href)
    })
  },
  postDownload(url: string, data?: any, filename?: string): Promise<void> {
    return service.post(ensureTrailingSlash(url), data, { responseType: 'blob' }).then(async (res) => {
      const blob = res.data as Blob
      const contentType = (res.headers['content-type'] as string) || ''
      if (contentType.includes('application/json')) {
        const text = await blob.text()
        try {
          const json = JSON.parse(text)
          ElMessage.error(json.message || '下载失败')
        } catch {
          ElMessage.error('下载失败')
        }
        return Promise.reject(new Error('download failed'))
      }
      let name = filename || 'download.xlsx'
      const disposition = res.headers['content-disposition'] as string | undefined
      if (disposition) {
        const utfMatch = /filename\*=UTF-8''([^;]+)/i.exec(disposition)
        const plainMatch = /filename="?([^";]+)"?/i.exec(disposition)
        if (utfMatch?.[1]) name = decodeURIComponent(utfMatch[1])
        else if (plainMatch?.[1]) name = plainMatch[1]
      }
      const link = document.createElement('a')
      link.href = URL.createObjectURL(blob)
      link.download = name
      link.click()
      URL.revokeObjectURL(link.href)
    })
  },
}
