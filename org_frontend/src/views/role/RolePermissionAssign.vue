<template>
  <PermissionTreeTransferAssign
    :visible="visible"
    title="分配权限"
    :perm-tree="permTree"
    :selected-ids="checkedIds"
    :loading="loading"
    :submitting="submitting"
    @update:visible="$emit('update:visible', $event)"
    @confirm="handleConfirm"
  />
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { permissionApi } from '@/api/permission'
import { roleApi } from '@/api/role'
import PermissionTreeTransferAssign from '@/components/PermissionTreeTransferAssign.vue'
import type { Permission } from '@/types/permission'

const props = defineProps<{ visible: boolean; roleId: number }>()
const emit = defineEmits<{ 'update:visible': [v: boolean]; saved: [] }>()

const loading = ref(false)
const submitting = ref(false)
const permTree = ref<Permission[]>([])
const checkedIds = ref<number[]>([])

/** 角色分配仅展示启用中的权限 */
function onlyEnabled(nodes: Permission[]): Permission[] {
  return nodes
    .filter((n) => n.status === 1)
    .map((n) => ({
      ...n,
      children: n.children?.length ? onlyEnabled(n.children) : [],
    }))
}

async function loadData() {
  if (!props.roleId) return
  loading.value = true
  try {
    const [permRes, rolePerm] = await Promise.all([
      permissionApi.manageTree(),
      roleApi.getPermissions(props.roleId),
    ])
    permTree.value = onlyEnabled(permRes.data || [])
    checkedIds.value = rolePerm.data?.permissionIds || []
  } catch {
    permTree.value = []
    checkedIds.value = []
  } finally {
    loading.value = false
  }
}

watch(
  () => [props.visible, props.roleId] as const,
  ([visible, roleId]) => {
    if (visible && roleId) loadData()
  },
  { immediate: true },
)

async function handleConfirm(ids: number[]) {
  submitting.value = true
  try {
    await roleApi.assignPermissions(props.roleId, ids)
    ElMessage.success({
      message: '权限分配成功。已绑定该角色的用户需重新登录后生效。',
      duration: 5000,
    })
    emit('update:visible', false)
    emit('saved')
  } finally {
    submitting.value = false
  }
}
</script>
