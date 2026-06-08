import { useMenuStore } from '@/store/menu'
import { usePermissionStore } from '@/store/permission'
import type { Menu } from '@/types/menu'

/** 目录节点（可仅有子菜单、无 component） */
export function isMenuDirectory(m: Menu): boolean {
  return m.menuType === 0
}

/** 侧栏是否展示（仅看「显示」，不看「启用」） */
export function isMenuSidebarVisible(m: Menu): boolean {
  return m.menuType !== 2 && m.visible === 1
}

/** 侧栏中是否按目录（可展开）渲染 */
export function isMenuSidebarDirectory(m: Menu): boolean {
  if (!isMenuSidebarVisible(m)) return false
  const children = (m.children || []).filter((c) => isMenuSidebarVisible(c))
  // 仪表盘等：目录无子项但绑定了页面组件 → 按单页菜单展示，可点击跳转
  if (isMenuDirectory(m)) {
    if (!children.length && m.component) return false
    return true
  }
  return children.length > 0
}

/** 是否可点击进入（显示 + 启用） */
export function isMenuRoutable(m: Menu): boolean {
  return isMenuSidebarVisible(m) && m.status === 1
}

/** 侧栏展示但已禁用 */
export function isMenuDisabled(m: Menu): boolean {
  return isMenuSidebarVisible(m) && m.status === 0
}

function normalizePath(path?: string): string {
  if (!path) return ''
  const p = path.startsWith('/') ? path : `/${path}`
  return p.replace(/\/+$/, '') || '/'
}

/** 仪表盘内隐藏子页（不在菜单树单独配置，随仪表盘权限开放） */
const DASHBOARD_SUB_PATHS = new Set(['/dashboard/projection'])

/** 可访问路由（仅启用且显示的菜单） */
export function collectAllowedPaths(menus: Menu[]): Set<string> {
  const paths = new Set<string>(['/profile'])
  function walk(items: Menu[]) {
    for (const m of items) {
      if (!isMenuRoutable(m)) continue
      if (m.path) paths.add(normalizePath(m.path))
      if (m.children?.length) walk(m.children)
    }
  }
  walk(menus)
  return paths
}

/** 路由 path -> 菜单上配置的 permission 编码（仅可路由菜单） */
export function collectPathPermissions(menus: Menu[]): Map<string, string> {
  const map = new Map<string, string>()
  function walk(items: Menu[]) {
    for (const m of items) {
      if (!isMenuRoutable(m)) continue
      const code = m.permission?.trim()
      if (m.path && code) map.set(normalizePath(m.path), code)
      if (m.children?.length) walk(m.children)
    }
  }
  walk(menus)
  return map
}

export function menuItemIndex(item: Menu): string {
  if (isMenuDisabled(item)) return `disabled-${item.id}`
  return normalizePath(item.path) || String(item.id)
}

/** 当前路径是否在已启用菜单路由内 */
export function isRouteAllowed(path: string): boolean {
  const menuStore = useMenuStore()
  if (!menuStore.menuTree.length) {
    const normalized = normalizePath(path)
    return normalized === '/profile' || normalized === '/force-change-password'
  }
  const normalized = normalizePath(path)
  const allowed = collectAllowedPaths(menuStore.menuTree)
  if (!allowed.has(normalized)) {
    if (DASHBOARD_SUB_PATHS.has(normalized) && allowed.has('/dashboard')) return true
    return false
  }
  const required = collectPathPermissions(menuStore.menuTree).get(normalized)
  if (!required) return true
  return usePermissionStore().hasPermission(required)
}
