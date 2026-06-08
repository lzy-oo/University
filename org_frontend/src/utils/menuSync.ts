import { useAuthStore } from '@/store/auth'

/** 菜单数据变更后同步侧栏与动态路由（已登录时） */
export async function syncMenuNavigation() {
  const authStore = useAuthStore()
  if (!authStore.token) return
  await authStore.generateDynamicRoutes()
}
