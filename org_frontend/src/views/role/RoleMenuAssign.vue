<template>
  <TreeTransferAssign
    :visible="visible"
    title="分配菜单权限"
    :menu-tree="menuTree"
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
import { menuApi } from '@/api/menu'
import { roleApi } from '@/api/role'
import TreeTransferAssign from '@/components/TreeTransferAssign.vue'
import { syncMenuNavigation } from '@/utils/menuSync'
import type { Menu } from '@/types/menu'

const props = defineProps<{ visible: boolean; roleId: number }>()
const emit = defineEmits<{ 'update:visible': [v: boolean]; saved: [] }>()

const loading = ref(false)
const submitting = ref(false)
const menuTree = ref<Menu[]>([])
const checkedIds = ref<number[]>([])

function stripButtons(nodes: Menu[]): Menu[] {
  return nodes
    .filter((n) => n.menuType !== 2)
    .map((n) => ({
      ...n,
      children: n.children?.length ? stripButtons(n.children) : [],
    }))
}

async function loadData() {
  if (!props.roleId) return
  loading.value = true
  try {
    const [menus, roleMenus] = await Promise.all([
      menuApi.manageTree(),
      roleApi.getMenus(props.roleId),
    ])
    menuTree.value = stripButtons(menus.data)
    checkedIds.value = roleMenus.data?.menuIds || []
  } catch {
    menuTree.value = []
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
    await roleApi.assignMenus(props.roleId, ids)
    ElMessage.success('菜单权限分配成功')
    await syncMenuNavigation()
    emit('update:visible', false)
    emit('saved')
  } finally {
    submitting.value = false
  }
}
</script>
