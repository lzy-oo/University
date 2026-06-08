<template>
  <div class="page-container log-list">
    <el-card shadow="never">
      <div class="page-header">
        <h3 class="page-title">系统日志</h3>
        <p class="page-desc">查询与导出用户操作记录，支持按模块、状态与时间筛选</p>
      </div>

      <PageSkeleton v-if="loading && isFirstLoad" :stats="0" type="table" />
      <template v-else>
        <el-alert
          v-if="logScoped"
          type="info"
          :closable="false"
          show-icon
          class="log-scope-alert"
          title="数据范围"
          description="当前仅展示您可管理部门成员的操作日志，无法查看其他部门记录。"
        />

        <div class="toolbar">
          <div class="toolbar-filters">
            <el-input
              v-model="queryParams.username"
              class="filter-input"
              placeholder="操作用户"
              clearable
            />
            <el-select v-model="queryParams.module" class="filter-select" placeholder="模块" clearable>
              <el-option label="用户管理" value="user" />
              <el-option label="角色管理" value="role" />
              <el-option label="菜单管理" value="menu" />
              <el-option label="权限管理" value="permission" />
              <el-option label="部门管理" value="department" />
              <el-option label="系统配置" value="config" />
            </el-select>
            <el-select v-model="queryParams.status" class="filter-select" placeholder="状态" clearable>
              <el-option label="成功" :value="1" />
              <el-option label="失败" :value="0" />
            </el-select>
            <el-date-picker
              v-model="dateRange"
              class="filter-date"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              value-format="YYYY-MM-DD"
            />
            <el-button type="primary" @click="fetchList">搜索</el-button>
          </div>
          <div class="toolbar-actions">
            <el-button v-permission="'log:clear'" type="danger" @click="handleClear">清空日志</el-button>
            <el-button v-permission="'log:export'" type="primary" @click="handleExport">导出</el-button>
          </div>
        </div>

        <el-table :data="list" v-loading="loading && !isFirstLoad" stripe class="data-table">
          <el-table-column prop="id" label="ID" width="70" />
          <el-table-column prop="username" label="操作用户" width="110" />
          <el-table-column prop="module" label="模块" width="100" />
          <el-table-column prop="operation" label="操作" width="100" />
          <el-table-column prop="requestUrl" label="请求URL" min-width="200" show-overflow-tooltip />
          <el-table-column prop="requestMethod" label="方法" width="70" />
          <el-table-column prop="ip" label="IP" width="130" />
          <el-table-column prop="duration" label="耗时(ms)" width="90" align="right" />
          <el-table-column prop="status" label="状态" width="70">
            <template #default="{ row }">
              <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
                {{ row.status === 1 ? '成功' : '失败' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createTime" label="操作时间" width="170" />
          <el-table-column label="操作" width="80" fixed="right">
            <template #default="{ row }">
              <el-button link type="primary" @click="handleDetail(row)">详情</el-button>
            </template>
          </el-table-column>
        </el-table>

        <el-pagination
          v-model:current-page="queryParams.page"
          v-model:page-size="queryParams.pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          class="pagination"
          @change="fetchList"
        />
      </template>
    </el-card>

    <el-dialog v-model="detailVisible" title="日志详情" width="600px">
      <el-descriptions :column="2" border v-if="currentLog">
        <el-descriptions-item label="操作用户">{{ currentLog.username }}</el-descriptions-item>
        <el-descriptions-item label="模块">{{ currentLog.module }}</el-descriptions-item>
        <el-descriptions-item label="操作">{{ currentLog.operation }}</el-descriptions-item>
        <el-descriptions-item label="请求方法">{{ currentLog.requestMethod }}</el-descriptions-item>
        <el-descriptions-item label="请求URL" :span="2">{{ currentLog.requestUrl }}</el-descriptions-item>
        <el-descriptions-item label="IP">{{ currentLog.ip }}</el-descriptions-item>
        <el-descriptions-item label="耗时">{{ currentLog.duration }}ms</el-descriptions-item>
        <el-descriptions-item label="请求参数" :span="2">{{ currentLog.requestParams }}</el-descriptions-item>
        <el-descriptions-item label="错误信息" :span="2" v-if="currentLog.errorMsg">{{ currentLog.errorMsg }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { logApi } from '@/api/log'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { useFirstLoad } from '@/composables/useFirstLoad'
import type { OperationLog } from '@/types/log'

const { isFirstLoad, markLoaded } = useFirstLoad()
const loading = ref(false)
const list = ref<OperationLog[]>([])
const total = ref(0)
const dateRange = ref<string[]>([])
const detailVisible = ref(false)
const currentLog = ref<OperationLog | null>(null)
const logScoped = ref(false)
const queryParams = reactive({
  page: 1,
  pageSize: 10,
  username: '',
  module: '',
  status: undefined as number | undefined,
})

async function fetchList() {
  loading.value = true
  try {
    const params = { ...queryParams } as Record<string, unknown>
    if (dateRange.value?.length === 2) {
      params.startTime = dateRange.value[0]
      params.endTime = dateRange.value[1]
    }
    const res = await logApi.list(params)
    list.value = res.data.records
    total.value = res.data.total
  } finally {
    loading.value = false
    markLoaded()
  }
}

function handleDetail(row: OperationLog) {
  currentLog.value = { ...row }
  detailVisible.value = true
}

async function handleClear() {
  await ElMessageBox.confirm('确定清空所有日志？', '清空日志', { type: 'warning' })
  await logApi.clear()
  ElMessage.success('日志已清空')
  fetchList()
}

async function handleExport() {
  const params: Record<string, unknown> = {
    username: queryParams.username || undefined,
    module: queryParams.module || undefined,
    status: queryParams.status,
  }
  if (dateRange.value?.length === 2) {
    params.startTime = dateRange.value[0]
    params.endTime = dateRange.value[1]
  }
  try {
    await logApi.export(params)
    ElMessage.success('导出成功')
  } catch {
    /* 错误已在 request 中提示 */
  }
}

async function loadStats() {
  try {
    const res = await logApi.stats()
    logScoped.value = !!res.data?.scoped
  } catch {
    /* ignore */
  }
}

onMounted(async () => {
  await loadStats()
  fetchList()
})
</script>

<style scoped lang="scss">
.log-scope-alert {
  margin-bottom: 16px;
}

.log-list .toolbar .filter-input {
  width: 160px;
}
.log-list .toolbar .filter-select {
  width: 110px;
}
.log-list .toolbar .filter-date {
  width: 240px !important;
}
</style>
