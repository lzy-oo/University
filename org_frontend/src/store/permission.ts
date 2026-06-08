import { defineStore } from 'pinia'
import { ref } from 'vue'
import { permissionImpliedBy } from '@/utils/permissionImplies'

export const usePermissionStore = defineStore('permission', () => {
  const permissions = ref<string[]>([])
  const roles = ref<string[]>([])

  function setPermissions(permList: string[]) {
    permissions.value = permList
  }

  function setRoles(roleList: string[]) {
    roles.value = roleList
  }

  function hasPermission(permissionCode: string): boolean {
    if (roles.value.includes('super_admin')) return true
    if (permissions.value.includes(permissionCode)) return true
    return permissionImpliedBy(permissionCode, permissions.value)
  }

  function hasAnyPermission(...codes: string[]): boolean {
    return codes.some((code) => hasPermission(code))
  }

  function hasRole(roleCode: string): boolean {
    return roles.value.includes(roleCode)
  }

  function clear() {
    permissions.value = []
    roles.value = []
  }

  return { permissions, roles, setPermissions, setRoles, hasPermission, hasAnyPermission, hasRole, clear }
})
