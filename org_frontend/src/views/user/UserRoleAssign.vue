<template>
  <el-dialog
    :model-value="visible"
    :title="`分配角色 — ${username || ''}`"
    width="480px"
    destroy-on-close
    @update:model-value="$emit('update:visible', $event)"
  >
    <el-form label-width="80px">
      <el-form-item label="用户">
        <span>{{ username }}</span>
        <span v-if="nickname" class="user-role-assign-meta">（{{ nickname }}）</span>
      </el-form-item>
      <el-form-item label="角色">
        <el-select
          v-model="selectedRoleIds"
          multiple
          filterable
          placeholder="请选择角色（可多选）"
          style="width: 100%"
        >
          <el-option
            v-for="r in roleList"
            :key="r.id"
            :label="r.roleName"
            :value="r.id"
            :disabled="r.status === 0"
          >
            <span>{{ r.roleName }}</span>
            <span class="user-role-assign-meta">{{ r.roleCode }}</span>
          </el-option>
        </el-select>
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="$emit('update:visible', false)">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { userApi } from '@/api/user'
import { roleApi } from '@/api/role'
import { usePermission } from '@/composables/usePermission'
import type { Role } from '@/types/role'

const { canRoleAssign } = usePermission()

const props = defineProps<{
  visible: boolean
  userId: number
  username?: string
  nickname?: string
}>()

const emit = defineEmits<{
  'update:visible': [v: boolean]
  saved: []
}>()

const submitting = ref(false)
const roleList = ref<Role[]>([])
const selectedRoleIds = ref<number[]>([])

watch(
  [() => props.visible, () => props.userId],
  async ([visible, userId]) => {
    if (!visible || !userId) return
    const [rolesRes, userRes] = await Promise.allSettled([
      roleApi.all(),
      userApi.detail(userId),
    ])
    roleList.value = rolesRes.status === 'fulfilled' ? rolesRes.value.data : []
    selectedRoleIds.value =
      userRes.status === 'fulfilled'
        ? userRes.value.data.roles?.map((r) => r.id) || []
        : []
  },
  { immediate: true },
)

async function handleSubmit() {
  if (!canRoleAssign.value) {
    ElMessage.warning('无权分配角色，需要 role:assign 权限')
    return
  }
  submitting.value = true
  try {
    await userApi.update(props.userId, { roleIds: selectedRoleIds.value })
    ElMessage.success({
      message: '角色分配成功。该用户需重新登录后，菜单与权限才会生效。',
      duration: 5000,
    })
    emit('update:visible', false)
    emit('saved')
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.user-role-assign-meta {
  margin-left: 8px;
  font-size: 12px;
  color: var(--el-text-color-secondary);
}
</style>
