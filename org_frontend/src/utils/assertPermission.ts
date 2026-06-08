import { ElMessage } from 'element-plus'
import { usePermissionStore } from '@/store/permission'

/** handler 内二次权限校验，无权限时提示并返回 false */
export function assertPermission(code: string, message?: string): boolean {
  const store = usePermissionStore()
  if (store.hasPermission(code)) return true
  ElMessage.warning(message || '无权执行此操作')
  return false
}
