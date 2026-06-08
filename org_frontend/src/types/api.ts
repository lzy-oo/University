export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

export interface PaginatedData<T> {
  records: T[]
  total: number
  page: number
  pageSize: number
  totalPages: number
}

export interface ImportResult {
  total: number
  success: number
  failure: number
  created?: number
  updated?: number
  errors: { row: number; message: string }[]
}
