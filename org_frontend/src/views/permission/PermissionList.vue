<template>
  <div class="page-container">
    <el-card shadow="never">
      <div class="page-header">
        <h3 class="page-title">权限管理</h3>
        <p class="page-desc">按模块树形管理菜单访问与接口操作权限（标准种子约 42 条，可用 sync_permissions 同步）</p>
      </div>
      <PageSkeleton v-if="loading && isFirstLoad" type="tree" :stats="0" />
      <template v-else>
      <div class="toolbar">
        <el-button type="primary" v-permission="'permission:add'" @click="handleAddRoot">
          新增权限
        </el-button>
        <el-button @click="toggleExpand">{{ allExpanded ? '折叠全部' : '展开全部' }}</el-button>
        <div class="toolbar-filters">
          <el-select v-model="filterType" placeholder="权限类型" clearable style="width: 120px;">
            <el-option label="菜单" :value="0" />
            <el-option label="接口" :value="1" />
          </el-select>
          <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 100px;">
            <el-option label="启用" :value="1" />
            <el-option label="禁用" :value="0" />
          </el-select>
          <el-input
            v-model="keyword"
            placeholder="搜索权限名称 / 编码"
            clearable
            style="width: 220px;"
            @keyup.enter="fetchTree"
          />
          <el-button type="primary" @click="fetchTree">查询</el-button>
        </div>
      </div>
      <el-table
        ref="tableRef"
        :data="permTree"
        row-key="id"
        :tree-props="{ children: 'children' }"
        v-loading="loading && !isFirstLoad"
        stripe
        class="data-table"
        default-expand-all
      >
        <el-table-column prop="permissionName" label="权限名称" min-width="160" show-overflow-tooltip />
        <el-table-column prop="permissionCode" label="权限编码" min-width="160" show-overflow-tooltip />
        <el-table-column label="权限类型" width="88" align="center">
          <template #default="{ row }">
            <el-tag :type="typeTagMap[row.permissionType]" size="small">
              {{ typeMap[row.permissionType] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="关联菜单" min-width="120" show-overflow-tooltip>
          <template #default="{ row }">{{ row.menuName || '—' }}</template>
        </el-table-column>
        <el-table-column label="API路径" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.apiPath" class="api-path">{{ row.apiPath }}</span>
            <span v-else>—</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.status === 1"
              inline-prompt
              active-text="启"
              inactive-text="禁"
              @change="handleStatusChange(row)"
              v-permission="'permission:edit'"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="handleEdit(row)" v-permission="'permission:edit'">
              编辑
            </el-button>
            <el-button
              link
              type="primary"
              v-if="!row.parentId && row.parent == null"
              @click="handleAddChild(row)"
              v-permission="'permission:add'"
            >
              添加权限
            </el-button>
            <el-popconfirm title="确定删除？子权限将一并删除" @confirm="handleDelete(row.id)" v-permission="'permission:delete'">
              <template #reference><el-button link type="danger">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      </template>
    </el-card>
    <PermissionForm
      v-model:visible="formVisible"
      :form-data="currentPermission"
      :perm-tree="permTree"
      @saved="fetchTree"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import type { TableInstance } from 'element-plus'
import { ElMessage } from 'element-plus'
import { permissionApi } from '@/api/permission'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { useFirstLoad } from '@/composables/useFirstLoad'
import PermissionForm from './PermissionForm.vue'
import type { Permission } from '@/types/permission'

const { isFirstLoad, markLoaded } = useFirstLoad()
const loading = ref(false)
const permTree = ref<Permission[]>([])
const formVisible = ref(false)
const currentPermission = ref<Partial<Permission>>({})
const allExpanded = ref(true)
const tableRef = ref<TableInstance>()
const keyword = ref('')
const filterType = ref<number | ''>('')
const filterStatus = ref<number | ''>('')

const typeMap: Record<number, string> = { 0: '菜单', 1: '接口' }
const typeTagMap: Record<number, string> = { 0: 'success', 1: 'warning' }

async function fetchTree() {
  loading.value = true
  try {
    const params: Record<string, string | number> = {}
    if (keyword.value.trim()) params.search = keyword.value.trim()
    if (filterType.value !== '') params.permissionType = filterType.value
    if (filterStatus.value !== '') params.status = filterStatus.value
    const res = await permissionApi.manageTree(params)
    permTree.value = res.data
  } finally {
    loading.value = false
    markLoaded()
  }
}

function walkToggle(rows: Permission[], expand: boolean) {
  rows.forEach((row) => {
    tableRef.value?.toggleRowExpansion(row, expand)
    if (row.children?.length) walkToggle(row.children, expand)
  })
}

function toggleExpand() {
  allExpanded.value = !allExpanded.value
  walkToggle(permTree.value, allExpanded.value)
}

function handleAddRoot() {
  currentPermission.value = { parentId: null, permissionType: 0 }
  formVisible.value = true
}

function handleAddChild(row: Permission) {
  currentPermission.value = {
    parentId: row.id,
    permissionType: 1,
    menuId: row.menu ?? undefined,
  }
  formVisible.value = true
}

function handleEdit(row: Permission) {
  currentPermission.value = {
    ...row,
    parentId: row.parentId ?? row.parent ?? null,
    menuId: row.menu ?? undefined,
  }
  formVisible.value = true
}

async function handleDelete(id: number) {
  await permissionApi.remove(id)
  ElMessage.success('删除成功')
  fetchTree()
}

async function handleStatusChange(row: Permission) {
  const next = row.status === 1 ? 0 : 1
  try {
    await permissionApi.updateStatus(row.id, next)
    ElMessage.success(next === 1 ? '已启用' : '已禁用')
    await fetchTree()
  } catch {
    await fetchTree()
  }
}

onMounted(fetchTree)
</script>

<style scoped lang="scss">
@import '@/styles/page.scss';

.toolbar {
  flex-wrap: wrap;
  gap: 8px;
}

.toolbar-filters {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.api-path {
  font-family: ui-monospace, monospace;
  font-size: 12px;
  color: var(--el-text-color-regular);
}
</style>
