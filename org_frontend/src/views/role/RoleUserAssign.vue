<template>
  <TransferAssign
    :visible="visible"
    :title="`分配用户 — ${roleName}`"
    left-title="未绑定此角色"
    right-title="已绑定此角色"
    :columns="columns"
    :all-items="allUsers"
    :selected-ids="checkedIds"
    :locked-ids="lockedUserIds"
    :alert-text="superAdminAlert"
    :submitting="submitting"
    @update:visible="$emit('update:visible', $event)"
    @confirm="handleConfirm"
  />
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { userApi } from '@/api/user'
import { roleApi } from '@/api/role'
import TransferAssign from '@/components/TransferAssign.vue'
import type { User } from '@/types/user'

const props = defineProps<{
  visible: boolean
  roleId: number
  roleName?: string
  roleCode?: string
}>()
const emit = defineEmits<{ 'update:visible': [v: boolean]; saved: [] }>()

const submitting = ref(false)
const allUsers = ref<(User & { deptLabel: string })[]>([])
const checkedIds = ref<number[]>([])

const isSuperAdminRole = computed(() => props.roleCode === 'super_admin')

const lockedUserIds = computed(() => {
  if (!isSuperAdminRole.value) return []
  return allUsers.value.filter((u) => u.isSuperuser).map((u) => u.id)
})

const superAdminAlert = computed(() =>
  isSuperAdminRole.value
    ? '超级管理员角色至少保留一名用户；标记为系统超级管理员的账号不可从本角色移除。'
    : '',
)

const columns = [
  { prop: 'username', label: '用户名', minWidth: 100 },
  { prop: 'nickname', label: '昵称', minWidth: 90 },
  { prop: 'deptLabel', label: '部门', minWidth: 100 },
]

async function loadUsers() {
  if (!props.roleId) return
  const [usersRes, roleUsers] = await Promise.allSettled([
    userApi.list({ page: 1, pageSize: 500, status: 1 }),
    roleApi.getUsers(props.roleId),
  ])
  allUsers.value =
    usersRes.status === 'fulfilled'
      ? usersRes.value.data.records.map((u) => ({
          ...u,
          deptLabel: u.departmentName || '—',
        }))
      : []
  checkedIds.value =
    roleUsers.status === 'fulfilled' ? roleUsers.value.data?.userIds || [] : []
}

watch(
  () => [props.visible, props.roleId] as const,
  async ([visible, roleId]) => {
    if (!visible || !roleId) return
    await loadUsers()
  },
  { immediate: true },
)

async function handleConfirm(ids: number[]) {
  if (isSuperAdminRole.value) {
    if (!ids.length) {
      ElMessage.warning('超级管理员角色至少需保留一名用户')
      return
    }
    const missingLocked = lockedUserIds.value.filter((id) => !ids.includes(id))
    if (missingLocked.length) {
      ElMessage.warning('系统超级管理员账号不可从本角色移除')
      return
    }
  }
  submitting.value = true
  try {
    await roleApi.assignUsers(props.roleId, ids)
    ElMessage.success({
      message: '用户分配成功。已变更角色的账号需重新登录后，菜单与权限才会生效。',
      duration: 5000,
    })
    emit('update:visible', false)
    emit('saved')
  } finally {
    submitting.value = false
  }
}
</script>
