import { computed } from 'vue'
import { usePermissionStore } from '@/store/permission'

/** 响应式权限判断（优于仅 mounted 的 v-permission，权限异步加载后会更新） */
export function usePermission() {
  const store = usePermissionStore()

  const hasPermission = (code: string) =>
    computed(() => store.hasPermission(code))

  return {
    hasPermission,
    canUserView: computed(() => store.hasPermission('user:view')),
    canUserAdd: computed(() => store.hasPermission('user:add')),
    canUserEdit: computed(() => store.hasPermission('user:edit')),
    canUserDelete: computed(() => store.hasPermission('user:delete')),
    canUserImport: computed(() => store.hasPermission('user:import')),
    canUserExport: computed(() => store.hasPermission('user:export')),
    canLogView: computed(() => store.hasPermission('log:view')),
    canLogClear: computed(() => store.hasPermission('log:clear')),
    canLogExport: computed(() => store.hasPermission('log:export')),
    canNl2sqlView: computed(() => store.hasPermission('nl2sql:view')),
    canNl2sqlRun: computed(() => store.hasPermission('nl2sql:run')),
    canNl2sqlModel: computed(() => store.hasPermission('nl2sql:model')),
    canNl2sqlDs: computed(() => store.hasPermission('nl2sql:ds')),
    canNl2sqlExport: computed(() => store.hasPermission('nl2sql:export')),
    canDeptView: computed(() => store.hasPermission('dept:view')),
    canDeptAdd: computed(() => store.hasPermission('dept:add')),
    canDeptEdit: computed(() => store.hasPermission('dept:edit')),
    canDeptDelete: computed(() => store.hasPermission('dept:delete')),
    canDeptMemberEdit: computed(() => store.hasPermission('dept:member:edit')),
    canDeptAdminEdit: computed(() => store.hasPermission('dept:admin:edit')),
    canDeptJoinApprove: computed(() => store.hasPermission('dept:join:approve')),
    canDeptJoinApply: computed(() => store.hasPermission('dept:join:apply')),
    canRoleView: computed(() => store.hasPermission('role:view')),
    canRoleAssign: computed(() => store.hasPermission('role:assign')),
    canAiUse: computed(() => store.hasPermission('ai:use')),
  }
}
