import { usePermissionStore } from '@/store/permission'
import { useMenuStore } from '@/store/menu'
import { isMenuRoutable } from '@/utils/menuNav'
import type { Menu } from '@/types/menu'

const SYSTEM_PERMS = [
  'user:view',
  'role:view',
  'menu:view',
  'permission:view',
  'dept:view',
  'log:view',
  'config:view',
  'dict:view',
] as const

/** 是否可访问系统管理相关路由 */
export function hasSystemAccess(): boolean {
  const store = usePermissionStore()
  if (store.hasRole('super_admin')) return true
  return SYSTEM_PERMS.some((p) => store.hasPermission(p))
}

export function isSystemPath(path: string): boolean {
  return path === '/system/dict' || path.startsWith('/system/')
}

function menuTreeHasDashboard(menus: Menu[]): boolean {
  for (const m of menus) {
    if (m.path === 'dashboard' && isMenuRoutable(m)) return true
    if (m.children?.length && menuTreeHasDashboard(m.children)) return true
  }
  return false
}

/** 是否可查看仪表盘（以菜单管理中是否分配「仪表盘」为准） */
export function canViewDashboard(): boolean {
  const menuStore = useMenuStore()
  if (menuStore.menuTree.length) {
    return menuTreeHasDashboard(menuStore.menuTree)
  }
  const store = usePermissionStore()
  return ['super_admin', 'hq_manager', 'dept_manager', 'hr_admin', 'finance_admin', 'market_staff'].some(
    (code) => store.hasRole(code),
  )
}

/** 登录后默认首页 */
export function getHomePath(): string {
  return canViewDashboard() ? '/dashboard' : '/profile'
}
