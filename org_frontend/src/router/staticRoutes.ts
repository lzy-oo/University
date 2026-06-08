import type { RouteRecordRaw } from 'vue-router'

export const staticRoutes: RouteRecordRaw[] = [
  {
    path: '/login',
    component: () => import('@/views/login/Login.vue'),
    meta: { hidden: true },
  },
  {
    path: '/register',
    component: () => import('@/views/login/Register.vue'),
    meta: { hidden: true },
  },
  {
    path: '/forgot-password',
    component: () => import('@/views/login/ForgotPassword.vue'),
    meta: { hidden: true },
  },
  {
    path: '/force-change-password',
    component: () => import('@/views/login/ForceChangePassword.vue'),
    meta: { hidden: true },
  },
  {
    path: '/404',
    component: () => import('@/views/error/NotFound.vue'),
    meta: { hidden: true },
  },
  // 勿在此注册根级通配路由：刷新时动态路由尚未注入，会先被重定向到 /404
]
