<template>
  <div class="dept-join-tab">
    <div class="dept-join-filters">
      <el-radio-group v-model="statusFilter" size="small" @change="loadList">
        <el-radio-button :value="0">待审批</el-radio-button>
        <el-radio-button :value="1">已通过</el-radio-button>
        <el-radio-button :value="2">已拒绝</el-radio-button>
        <el-radio-button :value="undefined">全部</el-radio-button>
      </el-radio-group>
    </div>
    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="username" label="申请人" min-width="100" />
      <el-table-column prop="nickname" label="昵称" min-width="90" />
      <el-table-column prop="reason" label="申请理由" min-width="160" show-overflow-tooltip />
      <el-table-column prop="status" label="状态" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="remark" label="处理备注" min-width="120" show-overflow-tooltip>
        <template #default="{ row }">{{ row.remark || '—' }}</template>
      </el-table-column>
      <el-table-column prop="createTime" label="申请时间" width="170">
        <template #default="{ row }">{{ formatTime(row.createTime) }}</template>
      </el-table-column>
      <el-table-column v-if="canManage" label="操作" width="160" fixed="right">
        <template #default="{ row }">
          <template v-if="row.status === 0">
            <el-button link type="primary" @click="handleApprove(row)">通过</el-button>
            <el-button link type="danger" @click="handleReject(row)">拒绝</el-button>
          </template>
          <span v-else class="text-muted">—</span>
        </template>
      </el-table-column>
    </el-table>
    <el-empty v-if="!loading && list.length === 0" description="暂无申请记录" />
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'
import { departmentApi } from '@/api/department'
import type { DeptJoinRequest } from '@/types/department'

const props = defineProps<{
  deptId: number | null
  canManage?: boolean
}>()

const emit = defineEmits<{ changed: [] }>()

const loading = ref(false)
const list = ref<DeptJoinRequest[]>([])
const statusFilter = ref<number | undefined>(0)

function statusLabel(s: number) {
  return ({ 0: '待审批', 1: '已通过', 2: '已拒绝' } as Record<number, string>)[s] ?? '—'
}

function statusType(s: number) {
  return ({ 0: 'warning', 1: 'success', 2: 'danger' } as Record<number, string>)[s] ?? 'info'
}

function formatTime(t?: string | null) {
  return t ? dayjs(t).format('YYYY-MM-DD HH:mm:ss') : '—'
}

async function loadList() {
  if (!props.deptId) {
    list.value = []
    return
  }
  loading.value = true
  try {
    const res = await departmentApi.joinRequests(props.deptId, statusFilter.value)
    list.value = res.data
  } finally {
    loading.value = false
  }
}

async function handleApprove(row: DeptJoinRequest) {
  await ElMessageBox.confirm(`通过「${row.username}」的加入申请？`, '审批', { type: 'info' })
  await departmentApi.approveJoinRequest(row.id)
  ElMessage.success('已通过')
  await loadList()
  emit('changed')
}

async function handleReject(row: DeptJoinRequest) {
  try {
    const { value } = await ElMessageBox.prompt('请输入拒绝原因（可选）', '拒绝申请', {
      confirmButtonText: '拒绝',
      cancelButtonText: '取消',
      inputPlaceholder: '处理备注',
    })
    await departmentApi.rejectJoinRequest(row.id, value || '')
    ElMessage.success('已拒绝')
    await loadList()
    emit('changed')
  } catch {
    /* 用户取消 */
  }
}

watch(() => props.deptId, () => loadList(), { immediate: true })
</script>

<style scoped>
.dept-join-filters {
  margin-bottom: 12px;
}
.text-muted {
  color: var(--el-text-color-secondary);
}
</style>
