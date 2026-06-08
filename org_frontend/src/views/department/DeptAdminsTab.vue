<template>
  <div class="dept-admins-tab">
    <div v-if="canManage" class="dept-admins-toolbar">
      <el-button type="primary" size="small" @click="openEdit">设置管理员</el-button>
    </div>
    <el-table :data="admins" v-loading="loading" stripe>
      <el-table-column type="index" label="序号" width="60" align="center" />
      <el-table-column prop="username" label="用户名" min-width="100" />
      <el-table-column prop="nickname" label="昵称" min-width="100" />
      <el-table-column prop="realName" label="真实姓名" min-width="100">
        <template #default="{ row }">{{ row.realName || '—' }}</template>
      </el-table-column>
      <el-table-column prop="telephone" label="手机号" width="120" />
    </el-table>
    <el-empty v-if="!loading && admins.length === 0" description="暂未设置部门管理员" />

    <el-dialog v-model="editVisible" title="设置部门管理员" width="520px" destroy-on-close @open="loadMemberOptions">
      <p class="dept-admins-hint">管理员可审批加入申请、管理本部门成员，不自动获得系统角色权限。</p>
      <el-select
        v-model="selectedAdminIds"
        multiple
        filterable
        placeholder="从本部门成员中选择"
        style="width: 100%;"
        :loading="optionLoading"
      >
        <el-option
          v-for="u in memberOptions"
          :key="u.id"
          :label="`${u.nickname || u.username}（${u.username}）`"
          :value="u.id"
        />
      </el-select>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { departmentApi } from '@/api/department'
import type { DeptAdmin, DeptMember } from '@/types/department'

const props = defineProps<{
  deptId: number | null
  canManage?: boolean
}>()

const emit = defineEmits<{ changed: [] }>()

const loading = ref(false)
const admins = ref<DeptAdmin[]>([])
const editVisible = ref(false)
const submitting = ref(false)
const optionLoading = ref(false)
const memberOptions = ref<DeptMember[]>([])
const selectedAdminIds = ref<number[]>([])

async function loadAdmins() {
  if (!props.deptId) {
    admins.value = []
    return
  }
  loading.value = true
  try {
    const res = await departmentApi.admins(props.deptId)
    admins.value = res.data
  } finally {
    loading.value = false
  }
}

async function loadMemberOptions() {
  if (!props.deptId) return
  optionLoading.value = true
  try {
    const res = await departmentApi.users(props.deptId)
    memberOptions.value = res.data
    selectedAdminIds.value = admins.value.map((a) => a.id)
  } finally {
    optionLoading.value = false
  }
}

function openEdit() {
  editVisible.value = true
}

async function handleSave() {
  if (!props.deptId) return
  submitting.value = true
  try {
    await departmentApi.updateAdmins(props.deptId, selectedAdminIds.value)
    ElMessage.success('管理员已更新')
    editVisible.value = false
    await loadAdmins()
    emit('changed')
  } finally {
    submitting.value = false
  }
}

watch(() => props.deptId, () => loadAdmins(), { immediate: true })
</script>

<style scoped>
.dept-admins-toolbar {
  margin-bottom: 12px;
}
.dept-admins-hint {
  margin: 0 0 12px;
  font-size: 13px;
  color: var(--el-text-color-secondary);
}
</style>
