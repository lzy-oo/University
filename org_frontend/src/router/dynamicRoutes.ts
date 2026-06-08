import type { RouteRecordRaw } from 'vue-router'
import type { Menu } from '@/types/menu'
import { isMenuRoutable, isMenuSidebarVisible } from '@/utils/menuNav'

const moduleMap: Record<string, () => Promise<any>> = {
  'system/user/UserList': () => import('@/views/user/UserList.vue'),
  'system/role/RoleList': () => import('@/views/role/RoleList.vue'),
  'system/menu/MenuTree': () => import('@/views/menu/MenuTree.vue'),
  'system/permission/PermissionList': () => import('@/views/permission/PermissionList.vue'),
  'system/department/DeptTree': () => import('@/views/department/DeptTree.vue'),
  'system/log/LogList': () => import('@/views/log/LogList.vue'),
  'system/config/ConfigList': () => import('@/views/config/ConfigList.vue'),
  'system/dict/DictManage': () => import('@/views/dict/DictManage.vue'),
  'dashboard/Dashboard': () => import('@/views/dashboard/Dashboard.vue'),
  'nl2sql/Nl2sqlQuery': () => import('@/views/nl2sql/Nl2sqlQuery.vue'),
  'nl2sql/DataSourceList': () => import('@/views/nl2sql/DataSourceList.vue'),
  'nl2sql/ModelList': () => import('@/views/nl2sql/ModelList.vue'),
  'nl2sql/QueryHistory': () => import('@/views/nl2sql/QueryHistory.vue'),
}

/** 将叶子菜单扁平注册到 main 下，避免嵌套路径重复（system + system/user => /system/system/user） */
export function generateRoutes(menus: Menu[]): RouteRecordRaw[] {
  const routes: RouteRecordRaw[] = []

  function walk(items: Menu[]) {
    for (const menu of items) {
      if (menu.menuType === 2 || !isMenuSidebarVisible(menu)) continue
      const navChildren = (menu.children || []).filter((c) => isMenuSidebarVisible(c))
      if (navChildren.length) {
        walk(navChildren)
      }
      if (!isMenuRoutable(menu)) continue
      if (!menu.component) continue
      // 目录无子菜单但配置了组件时（如仪表盘），直接注册路由
      if (navChildren.length && menu.menuType === 0) continue

      const path = menu.path?.replace(/^\//, '') || `menu_${menu.id}`
      routes.push({
        path,
        name: path.replace(/\//g, '_'),
        component: menu.isFrame
          ? () => import('@/components/IframePage.vue')
          : moduleMap[menu.component]
            ? moduleMap[menu.component]
            : () => import('@/views/error/NotFound.vue'),
        meta: {
          title: menu.menuName,
          icon: menu.icon,
          hidden: !menu.visible,
          permission: menu.permission?.trim() || undefined,
        },
      })
    }
  }

  walk(menus)
  return routes
}
