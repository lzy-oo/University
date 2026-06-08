<template>
  <div class="page-container config-list">
    <el-card shadow="never">
      <div class="page-header">
        <h3 class="page-title">系统配置</h3>
        <p class="page-desc">管理系统名称、安全策略、业务参数等全局配置项</p>
      </div>

      <PageSkeleton v-if="loading && isFirstLoad" :stats="4" />
      <template v-else>
      <el-row :gutter="12" class="stat-row">
        <el-col :xs="12" :sm="6">
          <MiniStat label="配置总数" :value="stats.total" icon="setting" />
        </el-col>
        <el-col :xs="12" :sm="6">
          <MiniStat label="已启用" :value="stats.enabled" tone="ok" icon="check" />
        </el-col>
        <el-col :xs="12" :sm="6">
          <MiniStat label="已禁用" :value="stats.disabled" tone="warn" icon="warn" />
        </el-col>
        <el-col :xs="12" :sm="6">
          <MiniStat label="JSON 配置" :value="stats.byType?.json ?? 0" icon="doc" />
        </el-col>
      </el-row>

      <div class="toolbar">
        <div class="toolbar-filters">
          <el-input
            v-model="keyword"
            class="filter-input"
            placeholder="搜索配置键 / 值 / 描述"
            clearable
            @keyup.enter="handleSearch"
          />
          <el-select v-model="typeFilter" class="filter-select" placeholder="类型" clearable>
            <el-option v-for="t in CONFIG_TYPE_OPTIONS" :key="t.value" :label="t.label" :value="t.value" />
          </el-select>
          <el-select v-model="statusFilter" class="filter-select" placeholder="状态" clearable>
            <el-option label="启用" :value="1" />
            <el-option label="禁用" :value="0" />
          </el-select>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </div>
        <div class="toolbar-actions">
          <el-button type="primary" v-permission="'config:add'" @click="handleAdd">新增配置</el-button>
          <el-button
            v-permission="'config:delete'"
            :disabled="!selectedIds.length"
            @click="handleBatchDelete"
          >
            批量删除
          </el-button>
          <el-button @click="fetchList">刷新</el-button>
        </div>
      </div>

      <el-table
        class="data-table"
        :data="list"
        v-loading="loading && !isFirstLoad"
        stripe
        row-key="id"
        @selection-change="(rows: SysConfig[]) => (selectedIds = rows.map((r) => r.id))"
      >
        <el-table-column type="selection" width="48" :selectable="rowSelectable" />
        <el-table-column prop="id" label="ID" width="64" align="center" />
        <el-table-column prop="configKey" label="配置键" min-width="140" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="config-key">{{ row.configKey }}</span>
            <el-tag v-if="isBuiltin(row.configKey)" size="small" type="warning" effect="plain" class="builtin-tag">
              内置
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="configValue" label="配置值" min-width="140" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.configType === 2">
              <el-tag :type="isTruthy(row.configValue) ? 'success' : 'info'" size="small">
                {{ isTruthy(row.configValue) ? 'true' : 'false' }}
              </el-tag>
            </span>
            <code v-else-if="row.configType === 3" class="value-code">{{ truncate(row.configValue, 60) }}</code>
            <span v-else>{{ row.configValue || '—' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="configType" label="类型" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="typeTag(row.configType)" size="small" effect="light">
              {{ typeLabel(row.configType) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="120" show-overflow-tooltip>
          <template #default="{ row }">{{ row.description || '—' }}</template>
        </el-table-column>
        <el-table-column prop="sortOrder" label="排序" width="64" align="center" />
        <el-table-column prop="status" label="状态" width="76" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.status === 1"
              @change="handleStatusToggle(row)"
              v-permission="'config:edit'"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="118" fixed="right" align="center">
          <template #default="{ row }">
            <TableRowActions :items="configActionItems(row)" @command="(cmd) => handleConfigAction(cmd, row)">
              <template #primary>
                <el-button link type="primary" v-permission="'config:edit'" @click="handleEdit(row)">编辑</el-button>
              </template>
            </TableRowActions>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next, jumper"
        @change="fetchList"
        class="pagination"
      />
      </template>
    </el-card>

    <ConfigForm v-model:visible="formVisible" :form-data="currentConfig" :is-edit="isEdit" @saved="onSaved" />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { configApi } from '@/api/config'
import { CONFIG_TYPE_OPTIONS } from '@/types/config'
import type { SysConfig, ConfigStats } from '@/types/config'
import ConfigForm from './ConfigForm.vue'
import MiniStat from '@/components/MiniStat.vue'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { useFirstLoad } from '@/composables/useFirstLoad'
import TableRowActions from '@/components/TableRowActions.vue'
import type { ActionItem } from '@/components/TableRowActions.vue'
import { usePermissionStore } from '@/store/permission'

const BUILTIN_KEYS = ['site_name', 'system_version', 'site_logo', 'footer_text', 'default_password']

const { isFirstLoad, markLoaded } = useFirstLoad()
const loading = ref(false)
const list = ref<SysConfig[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const keyword = ref('')
const typeFilter = ref<number | undefined>()
const statusFilter = ref<number | undefined>()
const selectedIds = ref<number[]>([])
const formVisible = ref(false)
const isEdit = ref(false)
const currentConfig = ref<Partial<SysConfig>>({})
const stats = reactive<ConfigStats>({ total: 0, enabled: 0, disabled: 0, byType: {} })

function typeLabel(t: number) {
  return CONFIG_TYPE_OPTIONS.find((x) => x.value === t)?.label ?? '字符串'
}

function typeTag(t: number) {
  return CONFIG_TYPE_OPTIONS.find((x) => x.value === t)?.tag ?? 'info'
}

function isBuiltin(key: string) {
  return BUILTIN_KEYS.includes(key)
}

function rowSelectable(row: SysConfig) {
  return !isBuiltin(row.configKey)
}

function isTruthy(v: string) {
  return ['true', '1', 'yes'].includes(String(v).toLowerCase())
}

function truncate(s: string, n: number) {
  return s.length > n ? s.slice(0, n) + '…' : s
}

async function loadStats() {
  const res = await configApi.stats()
  Object.assign(stats, res.data)
}

async function fetchList() {
  loading.value = true
  try {
    const res = await configApi.list({
      page: page.value,
      pageSize: pageSize.value,
      search: keyword.value || undefined,
      configType: typeFilter.value,
      status: statusFilter.value,
    })
    list.value = res.data.records
    total.value = res.data.total
  } finally {
    loading.value = false
    markLoaded()
  }
}

function handleSearch() {
  page.value = 1
  fetchList()
}

function handleReset() {
  keyword.value = ''
  typeFilter.value = undefined
  statusFilter.value = undefined
  page.value = 1
  fetchList()
}

function handleAdd() {
  isEdit.value = false
  currentConfig.value = {}
  formVisible.value = true
}

function handleEdit(row: SysConfig) {
  isEdit.value = true
  currentConfig.value = { ...row }
  formVisible.value = true
}

function handleCopy(row: SysConfig) {
  isEdit.value = false
  currentConfig.value = {
    configKey: `${row.configKey}_copy`,
    configValue: row.configValue,
    configType: row.configType,
    description: row.description,
    sortOrder: row.sortOrder,
    status: row.status,
  }
  formVisible.value = true
}

async function handleDelete(id: number) {
  await configApi.remove(id)
  ElMessage.success('删除成功')
  onSaved()
}

async function handleBatchDelete() {
  await ElMessageBox.confirm(`确定删除选中的 ${selectedIds.value.length} 项配置？`, '批量删除', { type: 'warning' })
  await configApi.batchDelete(selectedIds.value)
  ElMessage.success('批量删除成功')
  onSaved()
}

async function handleStatusToggle(row: SysConfig) {
  await configApi.update(row.id, { status: row.status === 1 ? 0 : 1 })
  ElMessage.success('状态已更新')
  fetchList()
  loadStats()
}

function onSaved() {
  fetchList()
  loadStats()
}

const permStore = usePermissionStore()

function configActionItems(row: SysConfig): ActionItem[] {
  const items: ActionItem[] = []
  if (permStore.hasPermission('config:add')) {
    items.push({ command: 'copy', label: '复制' })
  }
  if (permStore.hasPermission('config:delete') && !isBuiltin(row.configKey)) {
    items.push({ command: 'delete', label: '删除', danger: true, divided: !!items.length })
  }
  return items
}

async function handleConfigAction(cmd: string, row: SysConfig) {
  if (cmd === 'copy') return handleCopy(row)
  if (cmd === 'delete') {
    await ElMessageBox.confirm(`确定删除配置「${row.configKey}」？`, '删除配置', { type: 'warning' })
    await handleDelete(row.id)
  }
}

onMounted(async () => {
  await loadStats()
  await fetchList()
})
</script>

<style scoped lang="scss">
@import '@/styles/page.scss';

.config-key {
  font-family: ui-monospace, monospace;
  font-size: 13px;
  color: #1677ff;
}

.builtin-tag {
  margin-left: 6px;
  vertical-align: middle;
}

.value-code {
  font-size: 12px;
  color: #606266;
  background: #f5f5f5;
  padding: 2px 6px;
  border-radius: 4px;
}
</style>
