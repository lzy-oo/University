import { defineStore } from 'pinia'
import { ref } from 'vue'
import { userApi } from '@/api/user'
import { menuApi } from '@/api/menu'
import router from '@/router'
import { generateRoutes } from '@/router/dynamicRoutes'
import { useMenuStore } from '@/store/menu'
import { usePermissionStore } from '@/store/permission'
import type { UserInfo } from '@/types/user'
import type { LoginForm } from '@/types/user'
import {
  migrateAuthStorage,
  getAccessToken,
  getRefreshToken,
  setTokens,
  clearTokens,
} from '@/utils/authStorage'

migrateAuthStorage()

export const useAuthStore = defineStore('auth', () => {
  const token = ref(getAccessToken())
  const refreshTokenStr = ref(getRefreshToken())
  const userInfo = ref<UserInfo | null>(null)
  const dynamicRoutesLoaded = ref(false)
  const dynamicRouteNames = ref<string[]>([])

  async function login(credentials: LoginForm) {
    const res = await userApi.login(credentials)
    const { accessToken, refreshToken, user } = res.data
    token.value = accessToken
    refreshTokenStr.value = refreshToken
    setTokens(accessToken, refreshToken)
    userInfo.value = user
    const permissionStore = usePermissionStore()
    permissionStore.setRoles(user.roles || [])
    permissionStore.setPermissions(user.permissions || [])
  }

  async function fetchUserInfo() {
    const res = await userApi.getProfile()
    userInfo.value = res.data
    const permissionStore = usePermissionStore()
    permissionStore.setRoles(res.data.roles || [])
    permissionStore.setPermissions(res.data.permissions || [])
  }

  function clearDynamicRoutes() {
    dynamicRouteNames.value.forEach((name) => {
      if (router.hasRoute(name)) router.removeRoute(name)
    })
    dynamicRouteNames.value = []
    dynamicRoutesLoaded.value = false
    useMenuStore().menuTree = []
  }

  /** 根据当前用户菜单树注册动态路由（切换账号会先清除旧路由） */
  async function generateDynamicRoutes() {
    clearDynamicRoutes()
    const menuStore = useMenuStore()
    const res = await menuApi.tree()
    menuStore.menuTree = res.data
    const routes = generateRoutes(res.data)
    routes.forEach((route) => {
      const name = route.name as string
      if (name) {
        router.addRoute('main', route)
        dynamicRouteNames.value.push(name)
      }
    })
    const catchAllName = 'main_not_found'
    router.addRoute('main', {
      path: ':pathMatch(.*)*',
      name: catchAllName,
      component: () => import('@/views/error/NotFound.vue'),
      meta: { hidden: true },
    })
    dynamicRouteNames.value.push(catchAllName)
    dynamicRoutesLoaded.value = true
  }

  function logout() {
    token.value = ''
    refreshTokenStr.value = ''
    userInfo.value = null
    clearDynamicRoutes()
    usePermissionStore().clear()
    clearTokens()
    router.push('/login')
  }

  return { token, refreshTokenStr, userInfo, dynamicRoutesLoaded, login, fetchUserInfo, generateDynamicRoutes, logout }
})
