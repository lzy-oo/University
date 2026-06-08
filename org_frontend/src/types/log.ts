export interface OperationLog {
  id: number
  userId: number
  username: string
  module: string
  operation: string
  requestUrl: string
  requestMethod: string
  methodName: string
  requestParams: string
  ip: string
  userAgent: string
  duration: number
  status: number
  errorMsg: string
  createTime: string
}
