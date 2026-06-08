import { createRouter, createWebHistory, type RouteLocationNormalized } from 'vue-router'
import { staticRoutes } from './staticRoutes'
import { useAuthStore } from '@/store/auth'
import { ElMessage } from 'element-plus'
import { canViewDashboard, getHomePath } from '@/utils/access'
import { isRouteAllowed } from '@/utils/menuNav'
import { useSiteStore } from '@/store/site'

/** 刷新时若曾被根级通配重定向到 /404，用原始目标路径重新导航 */
function resolveIntendedFullPath(to: RouteLocationNormalized): string {
  if (to.redirectedFrom?.fullPath) return to.redirectedFrom.fullPath
  return to.fullPath
}

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'main',
      component: () => import('@/components/AppLayout.vue'),
      // 首页由路由守卫按登录态与角色跳转，勿写死 dashboard
      children: [
        {
          path: 'profile',
          component: () => import('@/views/user/UserProfile.vue'),
          meta: { title: '个人中心', icon: 'User' },
        },
        {
          path: 'dashboard/projection',
          component: () => import('@/views/dashboard/DashboardProjection.vue'),
          meta: { title: '态势投屏', hidden: true },
        },
      ],
    },
    ...staticRoutes,
  ],
})

const PUBLIC_PATHS = ['/login', '/register', '/forgot-password', '/404']
const FORCE_CHANGE_PATH = '/force-change-password'

function needsForceChangePassword(authStore: ReturnType<typeof useAuthStore>) {
  return !!authStore.userInfo?.mustChangePassword
}

function isPublicPath(path: string) {
  return PUBLIC_PATHS.includes(path)
}

router.beforeEach(async (to, _from, next) => {
  const authStore = useAuthStore()

  // 已登录用户访问登录/注册页 → 进入各自首页或强制改密
  if (authStore.token && (to.path === '/login' || to.path === '/register')) {
    return next(needsForceChangePassword(authStore) ? FORCE_CHANGE_PATH : getHomePath())
  }

  if (!authStore.token && !isPublicPath(to.path)) {
    return next('/login')
  }

  if (authStore.token && !authStore.userInfo) {
    try {
      await authStore.fetchUserInfo()
    } catch {
      authStore.logout()
      return next('/login')
    }
  }

  if (authStore.token && needsForceChangePassword(authStore) && to.path !== FORCE_CHANGE_PATH) {
    return next(FORCE_CHANGE_PATH)
  }

  if (authStore.token && !needsForceChangePassword(authStore) && to.path === FORCE_CHANGE_PATH) {
    return next(getHomePath())
  }

  if (authStore.token && !authStore.dynamicRoutesLoaded && !needsForceChangePassword(authStore)) {
    try {
      const intended = resolveIntendedFullPath(to)
      await authStore.fetchUserInfo()
      await authStore.generateDynamicRoutes()
      const pathOnly = intended.split(/[?#]/)[0]
      if (pathOnly === '/' || pathOnly === '') {
        return next({ path: getHomePath(), replace: true })
      }
      return next(intended)
    } catch {
      authStore.logout()
      return next('/login')
    }
  }

  // 根路径：按角色跳转首页（非一律进管理员仪表盘）
  if (authStore.token && (to.path === '/' || to.path === '')) {
    return next({ path: getHomePath(), replace: true })
  }

  if (authStore.token && to.path === '/dashboard' && !canViewDashboard()) {
    return next('/profile')
  }

  if (authStore.token && to.path === '/dashboard/projection' && !canViewDashboard()) {
    return next('/profile')
  }

  if (authStore.token && authStore.dynamicRoutesLoaded && !isPublicPath(to.path)) {
    if (!isRouteAllowed(to.path)) {
      ElMessage.warning('该菜单已禁用或不可见，无法访问')
      return next(getHomePath())
    }
  }

  next()
})

router.afterEach((to) => {
  const title = typeof to.meta.title === 'string' ? to.meta.title : undefined
  useSiteStore().applyDocumentTitle(title)
})

export default router
