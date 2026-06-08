<template>
  <div class="dept-members-tab">
    <div v-if="canManage && !isUnassigned" class="dept-members-toolbar">
      <el-button type="primary" size="small" @click="addVisible = true">添加成员</el-button>
    </div>
    <el-table :data="users" v-loading="loading" stripe class="data-table">
      <el-table-column type="index" label="序号" width="60" align="center" />
      <el-table-column prop="username" label="用户名" min-width="100" />
      <el-table-column prop="nickname" label="昵称" min-width="90" />
      <el-table-column prop="realName" label="真实姓名" min-width="90">
        <template #default="{ row }">{{ row.realName || '—' }}</template>
      </el-table-column>
      <el-table-column label="角色" min-width="140">
        <template #default="{ row }">
          <el-tag v-for="r in row.roles" :key="r.id" size="small" effect="plain" class="role-tag">
            {{ r.roleName }}
          </el-tag>
          <span v-if="!row.roles?.length" class="text-muted">—</span>
        </template>
      </el-table-column>
      <el-table-column prop="telephone" label="手机号" width="120" />
      <el-table-column prop="status" label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
            {{ row.status === 1 ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column v-if="canManage" label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button
            v-if="!isProtected(row)"
            link
            type="danger"
            @click="handleRemove(row)"
          >
            移出
          </el-button>
          <span v-else class="text-muted">受保护</span>
        </template>
      </el-table-column>
    </el-table>
    <el-empty v-if="!loading && users.length === 0" description="暂无成员" />

    <el-dialog v-model="addVisible" title="添加部门成员" width="520px" destroy-on-close @open="loadCandidates">
      <el-select
        v-model="selectedUserIds"
        multiple
        filterable
        placeholder="搜索用户名 / 昵称"
        style="width: 100%;"
        :loading="candidateLoading"
      >
        <el-option
          v-for="u in candidates"
          :key="u.id"
          :label="`${u.nickname || u.username}（${u.username}）`"
          :value="u.id"
        />
      </el-select>
      <template #footer>
        <el-button @click="addVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleAdd">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { departmentApi } from '@/api/department'
import type { DeptMember, DeptMemberCandidate } from '@/types/department'

const props = defineProps<{
  deptId: number | null
  isUnassigned?: boolean
  canManage?: boolean
}>()

const emit = defineEmits<{ changed: [] }>()

const loading = ref(false)
const users = ref<DeptMember[]>([])
const addVisible = ref(false)
const submitting = ref(false)
const candidateLoading = ref(false)
const candidates = ref<DeptMemberCandidate[]>([])
const selectedUserIds = ref<number[]>([])

function isProtected(row: DeptMember) {
  return (
    row.isSuperuser === true
    || row.username === 'admin'
    || row.username === '管理员'
    || row.roles?.some((r) => r.roleCode === 'super_admin')
  )
}

async function loadUsers() {
  if (!props.deptId && !props.isUnassigned) {
    users.value = []
    return
  }
  loading.value = true
  try {
    const res = props.isUnassigned
      ? await departmentApi.unassignedUsers()
      : await departmentApi.users(props.deptId!)
    users.value = res.data
  } finally {
    loading.value = false
  }
}

async function loadCandidates() {
  if (!props.deptId) return
  candidateLoading.value = true
  selectedUserIds.value = []
  try {
    const res = await departmentApi.memberCandidates(props.deptId)
    candidates.value = res.data
  } finally {
    candidateLoading.value = false
  }
}

async function handleAdd() {
  if (!props.deptId || !selectedUserIds.value.length) {
    ElMessage.warning('请选择用户')
    return
  }
  submitting.value = true
  try {
    await departmentApi.assignMembers(props.deptId, selectedUserIds.value)
    ElMessage.success('已添加成员')
    addVisible.value = false
    await loadUsers()
    emit('changed')
  } finally {
    submitting.value = false
  }
}

async function handleRemove(row: DeptMember) {
  const tip = props.isUnassigned
    ? '确定删除该用户？此操作请在用户管理中执行。'
    : `确定将「${row.username}」移出部门？移出后将归入「暂无部门」。`
  if (props.isUnassigned) return
  await ElMessageBox.confirm(tip, '移出部门', { type: 'warning' })
  await departmentApi.removeMember(props.deptId!, row.id)
  ElMessage.success('已移出部门')
  await loadUsers()
  emit('changed')
}

watch(
  () => [props.deptId, props.isUnassigned] as const,
  () => loadUsers(),
  { immediate: true },
)
</script>

<style scoped>
.dept-members-toolbar {
  margin-bottom: 12px;
}
.role-tag {
  margin-right: 4px;
}
.text-muted {
  color: var(--el-text-color-secondary);
  font-size: 13px;
}
</style>
