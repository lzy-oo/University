<template>
  <div class="page-container">
    <el-card shadow="never">
      <div class="page-header">
        <h3 class="page-title">角色管理</h3>
        <p class="page-desc">管理系统角色，分配菜单、权限与用户</p>
      </div>

      <PageSkeleton v-if="loading && isFirstLoad" :stats="3" />
      <template v-else>

      <el-row :gutter="12" class="stat-row">
        <el-col :xs="8" :sm="8">
          <MiniStat label="角色总数" :value="roleStats.total" icon="key" />
        </el-col>
        <el-col :xs="8" :sm="8">
          <MiniStat label="启用中" :value="roleStats.enabled" tone="ok" icon="check" />
        </el-col>
        <el-col :xs="8" :sm="8">
          <MiniStat label="已关联用户" :value="roleStats.linkedUsers" icon="user" />
        </el-col>
      </el-row>

      <div class="toolbar">
        <div class="toolbar-filters">
          <el-input
            v-model="keyword"
            class="filter-input"
            placeholder="搜索角色名称 / 编码"
            clearable
            @keyup.enter="handleSearch"
          />
          <el-select v-model="statusFilter" class="filter-select" placeholder="状态" clearable>
            <el-option label="启用" :value="1" />
            <el-option label="禁用" :value="0" />
          </el-select>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </div>
        <div class="toolbar-actions">
          <el-button type="primary" v-permission="'role:add'" @click="handleAdd">新增角色</el-button>
          <el-button
            v-permission="'role:delete'"
            :disabled="!selectedIds.length"
            @click="handleBatchDelete"
          >
            批量删除
          </el-button>
        </div>
      </div>

      <el-table
        class="data-table"
        :data="list"
        v-loading="loading && !isFirstLoad"
        row-key="id"
        stripe
        @selection-change="(rows: Role[]) => (selectedIds = rows.map((r) => r.id))"
      >
        <el-table-column type="selection" width="48" :selectable="rowSelectable" />
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column prop="roleName" label="角色名称" min-width="108" show-overflow-tooltip />
        <el-table-column prop="roleCode" label="角色编码" width="130">
          <template #default="{ row }">
            <el-tag type="info" size="small" effect="plain">{{ row.roleCode }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="160" show-overflow-tooltip />
        <el-table-column prop="sortOrder" label="排序" width="64" align="center" />
        <el-table-column label="关联" width="168" align="center">
          <template #default="{ row }">
            <div class="assoc-chips">
              <span class="chip chip-user">用户 {{ row.userCount ?? 0 }}</span>
              <span class="chip chip-menu">菜单 {{ row.menuCount ?? 0 }}</span>
              <span class="chip chip-perm">权限 {{ row.permissionCount ?? 0 }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="90" align="center">
          <template #default="{ row }">
            <el-switch
              v-if="!isProtectedRole(row.roleCode)"
              :model-value="row.status === 1"
              @change="handleStatusChange(row)"
              v-permission="'role:edit'"
            />
            <el-tag v-else type="success" size="small">启用</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="118" fixed="right" align="center">
          <template #default="{ row }">
            <TableRowActions :items="roleActionItems(row)" @command="(cmd) => handleRoleAction(cmd, row)">
              <template #primary>
                <el-button link type="primary" v-permission="'role:edit'" @click="handleEdit(row)">编辑</el-button>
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

    <RoleForm v-model:visible="formVisible" :form-data="currentRole" :is-edit="isEdit" @saved="onSaved" />
    <RoleMenuAssign v-model:visible="menuVisible" :role-id="currentRole.id!" @saved="fetchList" />
    <RolePermissionAssign v-model:visible="permVisible" :role-id="currentRole.id!" @saved="fetchList" />
    <RoleUserAssign
      v-if="currentRole.id"
      v-model:visible="userVisible"
      :role-id="currentRole.id"
      :role-name="currentRole.roleName"
      :role-code="currentRole.roleCode"
      @saved="onSaved"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { roleApi } from '@/api/role'
import RoleForm from './RoleForm.vue'
import RoleMenuAssign from './RoleMenuAssign.vue'
import RolePermissionAssign from './RolePermissionAssign.vue'
import RoleUserAssign from './RoleUserAssign.vue'
import TableRowActions from '@/components/TableRowActions.vue'
import MiniStat from '@/components/MiniStat.vue'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { useFirstLoad } from '@/composables/useFirstLoad'
import type { ActionItem } from '@/components/TableRowActions.vue'
import type { Role } from '@/types/role'
import { usePermissionStore } from '@/store/permission'
import type { RoleStats } from '@/types/role'

const { isFirstLoad, markLoaded } = useFirstLoad()
const loading = ref(false)
const list = ref<Role[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const keyword = ref('')
const statusFilter = ref<number | undefined>()
const selectedIds = ref<number[]>([])
const formVisible = ref(false)
const menuVisible = ref(false)
const permVisible = ref(false)
const userVisible = ref(false)
const isEdit = ref(false)
const currentRole = ref<Partial<Role>>({})
const roleStats = reactive<RoleStats>({ total: 0, enabled: 0, linkedUsers: 0 })

const PROTECTED_ROLE_CODES = ['super_admin', 'employee']

function isProtectedRole(code?: string) {
  return !!code && PROTECTED_ROLE_CODES.includes(code)
}

function rowSelectable(row: Role) {
  return !isProtectedRole(row.roleCode)
}

async function loadStats() {
  const res = await roleApi.stats()
  Object.assign(roleStats, res.data)
}

async function fetchList() {
  loading.value = true
  try {
    const res = await roleApi.list({
      page: page.value,
      pageSize: pageSize.value,
      search: keyword.value || undefined,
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
  statusFilter.value = undefined
  page.value = 1
  fetchList()
}

function handleAdd() {
  isEdit.value = false
  currentRole.value = {}
  formVisible.value = true
}

function handleEdit(row: Role) {
  isEdit.value = true
  currentRole.value = { ...row }
  formVisible.value = true
}

async function handleDelete(id: number) {
  try {
    await roleApi.remove(id)
    ElMessage.success('删除成功')
    onSaved()
  } catch {
    /* message from interceptor */
  }
}

async function handleBatchDelete() {
  await ElMessageBox.confirm(`确定删除选中的 ${selectedIds.value.length} 个角色？`, '批量删除', { type: 'warning' })
  await roleApi.batchDelete(selectedIds.value)
  ElMessage.success('批量删除成功')
  onSaved()
}

async function handleStatusChange(row: Role) {
  await roleApi.updateStatus(row.id, row.status === 1 ? 0 : 1)
  ElMessage.success('状态更新成功')
  fetchList()
}

function handleAssignMenu(row: Role) {
  currentRole.value = row
  menuVisible.value = true
}

function handleAssignPerm(row: Role) {
  currentRole.value = row
  permVisible.value = true
}

function handleAssignUser(row: Role) {
  currentRole.value = row
  userVisible.value = true
}

const permStore = usePermissionStore()

function roleActionItems(row: Role): ActionItem[] {
  const items: ActionItem[] = []
  // 分配菜单/权限/用户由 role:assign 控制，与后端 PUT 一致（非 role:edit）
  if (permStore.hasPermission('role:assign')) {
    items.push(
      { command: 'menu', label: '分配菜单' },
      { command: 'perm', label: '分配权限' },
      { command: 'user', label: '分配用户' },
    )
  }
  if (permStore.hasPermission('role:delete') && !isProtectedRole(row.roleCode)) {
    items.push({ command: 'delete', label: '删除', danger: true, divided: true })
  }
  return items
}

async function handleRoleAction(cmd: string, row: Role) {
  if (cmd === 'menu') return handleAssignMenu(row)
  if (cmd === 'perm') return handleAssignPerm(row)
  if (cmd === 'user') return handleAssignUser(row)
  if (cmd === 'delete') {
    await ElMessageBox.confirm(`确定删除角色「${row.roleName}」？`, '删除角色', { type: 'warning' })
    await handleDelete(row.id)
  }
}

function onSaved() {
  fetchList()
  loadStats()
}

onMounted(async () => {
  await loadStats()
  await fetchList()
})
</script>

<style scoped lang="scss">
@import '@/styles/page.scss';
</style>
