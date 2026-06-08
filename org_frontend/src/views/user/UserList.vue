<template>

  <div class="page-container user-list">

    <el-card shadow="never">

      <div class="page-header">

        <h3 class="page-title">用户管理</h3>

        <p class="page-desc">管理系统用户账号、角色与部门归属</p>

      </div>

      <PageSkeleton v-if="loading && isFirstLoad" :stats="4" />
      <template v-else>

      <el-alert
        v-if="userStats.scopeEmpty"
        type="warning"
        :closable="false"
        show-icon
        class="user-scope-alert"
        title="暂无数据范围"
        description="您的账号未关联可管理的部门（非部门负责人、未任职部门或未设部门管理员）。请联系管理员分配部门或负责人后再查看用户。"
      />
      <el-alert
        v-else-if="userStats.scoped"
        type="info"
        :closable="false"
        show-icon
        class="user-scope-alert"
        title="数据范围"
        description="当前仅展示您可管理部门及其下级内的用户，无法查看或操作其他部门人员。"
      />

      <el-row :gutter="12" class="stat-row">
        <el-col :xs="12" :sm="6">
          <MiniStat label="用户总数" :value="userStats.total" icon="user" />
        </el-col>
        <el-col :xs="12" :sm="6">
          <MiniStat label="启用中" :value="userStats.enabled" tone="ok" icon="check" />
        </el-col>
        <el-col :xs="12" :sm="6">
          <MiniStat label="已分配角色" :value="userStats.withRole" icon="key" />
        </el-col>
        <el-col :xs="12" :sm="6">
          <MiniStat label="未分配角色" :value="userStats.noRole" tone="warn" icon="warn" />
        </el-col>
      </el-row>



      <div class="toolbar">

        <el-input

          v-model="queryParams.keyword"

          placeholder="用户名 / 昵称 / 邮箱 / 手机"

          clearable

          style="width: 240px;"

          @keyup.enter="fetchList"

        />

        <DeptTreeSelect
          v-model="queryParams.departmentId"
          :data="deptOptions"
          placeholder="部门"
          clearable
          :popover-width="480"
          style="width: 200px; margin-left: 12px; flex-shrink: 0;"
        />

        <el-select

          v-model="queryParams.roleId"

          placeholder="角色"

          clearable

          style="width: 140px; margin-left: 12px;"

        >

          <el-option v-for="r in roleOptions" :key="r.id" :label="r.roleName" :value="r.id" />

        </el-select>

        <el-select v-model="queryParams.status" placeholder="状态" clearable style="width: 110px; margin-left: 12px;">

          <el-option label="启用" :value="1" />

          <el-option label="禁用" :value="0" />

        </el-select>

        <el-button type="primary" @click="handleSearch">查询</el-button>

        <el-button @click="handleReset">重置</el-button>

        <div style="flex: 1;" />

        <el-button v-if="canUserAdd" type="primary" @click="handleAdd">新增用户</el-button>

        <el-button v-if="canUserDelete" :disabled="!selectedIds.length" @click="handleBatchDelete">

          批量删除

        </el-button>

        <ExcelUpload
          v-if="canUserImport"
          ref="uploadRef"
          @upload="handleImport"
          @download-template="handleDownloadTemplate"
          @download-errors="handleDownloadErrors"
        />

        <el-button v-if="canUserExport" @click="handleExport">导出</el-button>

      </div>



      <el-table

        :data="list"

        v-loading="loading && !isFirstLoad"

        stripe
        class="data-table"

        :row-class-name="protectedRowClass"

        @selection-change="(rows: User[]) => (selectedIds = rows.map((r) => r.id))"

      >

        <el-table-column type="selection" width="48" :selectable="rowSelectable" />

        <el-table-column prop="id" label="ID" width="64" align="center" />

        <el-table-column prop="username" label="用户名" min-width="110" show-overflow-tooltip />

        <el-table-column prop="nickname" label="昵称" min-width="100" />

        <el-table-column prop="realName" label="真实姓名" min-width="100">

          <template #default="{ row }">{{ row.realName || '—' }}</template>

        </el-table-column>

        <el-table-column prop="email" label="邮箱" min-width="160" show-overflow-tooltip />

        <el-table-column prop="telephone" label="手机号" width="130">

          <template #default="{ row }">{{ row.telephone || '—' }}</template>

        </el-table-column>

        <el-table-column prop="departmentName" label="部门" width="120">

          <template #default="{ row }">{{ row.departmentName || '—' }}</template>

        </el-table-column>

        <el-table-column label="角色" min-width="160">

          <template #default="{ row }">

            <div
              class="role-cell"
              :class="{ 'role-cell--clickable': canAssignRole(row) }"
              @click="canAssignRole(row) && handleAssignRole(row)"
            >

              <template v-if="row.roles?.length">

                <el-tag
                  v-for="r in row.roles"
                  :key="r.id"
                  size="small"
                  type="primary"
                  effect="plain"
                  class="role-tag"
                >
                  {{ r.roleName }}
                </el-tag>

              </template>

              <el-tag
                v-else-if="canAssignRole(row)"
                size="small"
                type="info"
                effect="plain"
                class="role-tag role-tag--empty"
              >
                分配角色
              </el-tag>

              <span v-else class="role-empty">未分配</span>

            </div>

          </template>

        </el-table-column>

        <el-table-column prop="status" label="状态" width="80" align="center">

          <template #default="{ row }">

            <el-tag v-if="isProtectedUser(row)" :type="row.status === 1 ? 'success' : 'info'" size="small">

              {{ row.status === 1 ? '启用' : '禁用' }}

            </el-tag>

            <el-switch

              v-else

              :model-value="row.status === 1"

              @change="handleStatusChange(row)"

              v-permission="'user:edit'"

            />

          </template>

        </el-table-column>

        <el-table-column prop="lastLoginTime" label="最后登录" width="170">

          <template #default="{ row }">{{ formatTime(row.lastLoginTime) }}</template>

        </el-table-column>

        <el-table-column label="操作" width="260" fixed="right">

          <template #default="{ row }">

            <el-button link type="primary" @click="handleDetail(row)">详情</el-button>

            <template v-if="isProtectedUser(row)">

              <span class="op-forbidden">禁止操作</span>

            </template>

            <template v-else>

              <el-button v-if="canUserEdit" link type="primary" @click="handleEdit(row)">编辑</el-button>

              <el-button v-if="canUserEdit" link type="primary" @click="handleResetPassword(row)">重置密码</el-button>

              <el-popconfirm

                v-if="canUserDelete"

                title="确定删除该用户？"

                @confirm="handleDelete(row.id)"

              >

                <template #reference><el-button link type="danger">删除</el-button></template>

              </el-popconfirm>

            </template>

          </template>

        </el-table-column>

      </el-table>



      <el-pagination

        v-model:current-page="queryParams.page"

        v-model:page-size="queryParams.pageSize"

        :total="total"

        :page-sizes="[10, 20, 50]"

        layout="total, sizes, prev, pager, next, jumper"

        @change="fetchList"

        class="pagination"

      />

      </template>

    </el-card>



    <UserForm v-model:visible="formVisible" :form-data="currentUser" :is-edit="isEdit" @saved="onSaved" />

    <UserRoleAssign
      v-model:visible="roleAssignVisible"
      :user-id="roleAssignUser.id"
      :username="roleAssignUser.username"
      :nickname="roleAssignUser.nickname"
      @saved="onSaved"
    />



    <el-drawer v-model="detailVisible" title="用户详情" size="420px">

      <el-descriptions v-if="detailUser" :column="1" border>

        <el-descriptions-item label="用户名">{{ detailUser.username }}</el-descriptions-item>

        <el-descriptions-item label="昵称">{{ detailUser.nickname }}</el-descriptions-item>

        <el-descriptions-item label="真实姓名">{{ detailUser.realName || '—' }}</el-descriptions-item>

        <el-descriptions-item label="性别">{{ genderLabel(detailUser.gender) }}</el-descriptions-item>

        <el-descriptions-item label="邮箱">{{ detailUser.email || '—' }}</el-descriptions-item>

        <el-descriptions-item label="手机号">{{ detailUser.telephone || '—' }}</el-descriptions-item>

        <el-descriptions-item label="部门">{{ detailUser.departmentName || '—' }}</el-descriptions-item>

        <el-descriptions-item label="角色">

          <el-tag v-for="r in detailUser.roles" :key="r.id" size="small" style="margin-right: 6px;">{{ r.roleName }}</el-tag>

          <span v-if="!detailUser.roles?.length">未分配</span>

        </el-descriptions-item>

        <el-descriptions-item label="状态">

          <el-tag :type="detailUser.status === 1 ? 'success' : 'danger'" size="small">

            {{ detailUser.status === 1 ? '启用' : '禁用' }}

          </el-tag>

        </el-descriptions-item>

        <el-descriptions-item label="创建时间">{{ formatTime(detailUser.createTime) }}</el-descriptions-item>

        <el-descriptions-item label="最后登录">{{ formatTime(detailUser.lastLoginTime) }}</el-descriptions-item>

      </el-descriptions>

    </el-drawer>

  </div>

</template>



<script setup lang="ts">

import { ref, reactive, onMounted } from 'vue'

import { ElMessage, ElMessageBox } from 'element-plus'

import dayjs from 'dayjs'

import { userApi } from '@/api/user'

import { roleApi } from '@/api/role'

import { departmentApi } from '@/api/department'

import ExcelUpload from '@/components/ExcelUpload.vue'
import MiniStat from '@/components/MiniStat.vue'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { useFirstLoad } from '@/composables/useFirstLoad'
import DeptTreeSelect from '@/components/DeptTreeSelect.vue'

import UserForm from './UserForm.vue'
import UserRoleAssign from './UserRoleAssign.vue'

import type { User } from '@/types/user'

import type { Role } from '@/types/role'

import type { Department } from '@/types/department'

import type { UserStats } from '@/types/user'
import type { ImportResult } from '@/types/api'
import { usePermission } from '@/composables/usePermission'
import { assertPermission } from '@/utils/assertPermission'

const { canUserAdd, canUserEdit, canUserDelete, canUserImport, canUserExport, canRoleAssign } = usePermission()

const { isFirstLoad, markLoaded } = useFirstLoad()
const loading = ref(false)

const list = ref<User[]>([])

const total = ref(0)

const selectedIds = ref<number[]>([])

const formVisible = ref(false)

const detailVisible = ref(false)

const isEdit = ref(false)

const currentUser = ref<Partial<User>>({})

const detailUser = ref<User | null>(null)

const roleAssignVisible = ref(false)

const roleAssignUser = reactive({ id: 0, username: '', nickname: '' })

const uploadRef = ref()

const roleOptions = ref<Role[]>([])

const deptOptions = ref<Department[]>([])

const userStats = reactive<UserStats>({ total: 0, enabled: 0, withRole: 0, noRole: 0 })



const queryParams = reactive({

  page: 1,

  pageSize: 10,

  keyword: '',

  status: undefined as number | undefined,

  departmentId: undefined as number | undefined,

  roleId: undefined as number | undefined,

})



function genderLabel(g?: number) {

  return ({ 0: '未知', 1: '男', 2: '女' } as Record<number, string>)[g ?? 0] || '未知'

}



function formatTime(t?: string | null) {

  return t ? dayjs(t).format('YYYY-MM-DD HH:mm:ss') : '—'

}



function isProtectedUser(row: User) {

  return (

    row.isSuperuser === true

    || row.username === '管理员'

    || row.username === 'admin'

    || row.roles?.some((r) => r.roleCode === 'super_admin')

  )

}



function canAssignRole(row: User) {

  return canRoleAssign.value && !isProtectedUser(row)

}



function rowSelectable(row: User) {

  return !isProtectedUser(row)

}



function protectedRowClass({ row }: { row: User }) {

  return isProtectedUser(row) ? 'row-protected' : ''

}



async function loadMeta() {
  const [statsRes, rolesRes, deptsRes] = await Promise.allSettled([
    userApi.stats(),
    roleApi.all(),
    departmentApi.options(),
  ])
  if (statsRes.status === 'fulfilled') {
    Object.assign(userStats, statsRes.value.data)
  }
  if (rolesRes.status === 'fulfilled') {
    roleOptions.value = rolesRes.value.data
  }
  if (deptsRes.status === 'fulfilled') {
    deptOptions.value = deptsRes.value.data
  }
}



async function fetchList() {

  loading.value = true

  try {

    const res = await userApi.list({

      page: queryParams.page,

      pageSize: queryParams.pageSize,

      search: queryParams.keyword || undefined,

      status: queryParams.status,

      department: queryParams.departmentId,

      roleId: queryParams.roleId,

    })

    list.value = res.data.records

    total.value = res.data.total

  } finally {
    loading.value = false
    markLoaded()
  }

}



function handleSearch() {

  queryParams.page = 1

  fetchList()

}



function handleReset() {

  queryParams.keyword = ''

  queryParams.status = undefined

  queryParams.departmentId = undefined

  queryParams.roleId = undefined

  queryParams.page = 1

  fetchList()

}



function handleAdd() {
  if (!assertPermission('user:add')) return

  isEdit.value = false

  currentUser.value = {}

  formVisible.value = true

}



function handleEdit(row: User) {
  if (!assertPermission('user:edit')) return

  isEdit.value = true

  currentUser.value = { ...row }

  formVisible.value = true

}



function handleAssignRole(row: User) {
  if (!assertPermission('role:assign')) return

  roleAssignUser.id = row.id

  roleAssignUser.username = row.username

  roleAssignUser.nickname = row.nickname

  roleAssignVisible.value = true

}



async function handleDetail(row: User) {

  const res = await userApi.detail(row.id)

  detailUser.value = res.data

  detailVisible.value = true

}



async function handleDelete(id: number) {
  if (!assertPermission('user:delete')) return

  await userApi.remove(id)

  ElMessage.success('删除成功')

  onSaved()

}



async function handleBatchDelete() {
  if (!assertPermission('user:delete')) return

  await ElMessageBox.confirm(`确定删除选中的 ${selectedIds.value.length} 个用户？`, '批量删除', { type: 'warning' })

  await userApi.batchDelete(selectedIds.value)

  ElMessage.success('批量删除成功')

  onSaved()

}



async function handleStatusChange(row: User) {
  if (!assertPermission('user:edit')) return

  await userApi.updateStatus(row.id, row.status === 1 ? 0 : 1)

  ElMessage.success('状态更新成功')

  fetchList()

}



async function handleResetPassword(row: User) {
  if (!assertPermission('user:edit')) return

  await ElMessageBox.confirm(`确定重置用户「${row.username}」的密码？`, '重置密码', { type: 'warning' })

  const res = await userApi.resetPassword(row.id)
  await ElMessageBox.alert(
    res.message || '密码已重置。请通过安全渠道（电话、当面等）告知用户新密码，并督促其下次登录后修改。',
    '重置成功',
    { confirmButtonText: '知道了', type: 'success' },
  )

}



async function handleDownloadTemplate() {
  uploadRef.value?.setDownloading(true)
  try {
    await userApi.downloadImportTemplate()
    ElMessage.success('模板已下载')
  } finally {
    uploadRef.value?.setDownloading(false)
  }
}

async function handleDownloadErrors(errors: ImportResult['errors']) {
  if (!errors?.length) return
  try {
    await userApi.downloadImportErrorReport(errors)
    ElMessage.success('错误报告已下载')
  } catch {
    /* request 已提示 */
  }
}

async function handleImport(file: File) {
  try {
    await ElMessageBox.confirm(
      '将按「用户名」匹配：已存在则更新资料与角色，不存在则新增。超级管理员不会被修改。是否继续？',
      '批量导入用户',
      { type: 'info', confirmButtonText: '开始导入', cancelButtonText: '取消' },
    )
  } catch {
    return
  }
  uploadRef.value?.setUploading(true)
  try {
    const res = await userApi.importUsers(file, 'upsert')
    uploadRef.value?.setResult(res.data)
    const d = res.data
    if (d.failure && d.success) {
      ElMessage.warning(res.message || '部分导入成功')
    } else if (d.failure && !d.success) {
      ElMessage.error(res.message || '导入失败')
    } else {
      ElMessage.success(res.message || '导入成功')
    }
    if (d.success) {
      onSaved()
    }
  } finally {
    uploadRef.value?.setUploading(false)
  }
}



async function handleExport() {
  try {
    await userApi.export({
      search: queryParams.keyword || undefined,
      status: queryParams.status,
      department: queryParams.departmentId,
      roleId: queryParams.roleId,
    })
    ElMessage.success('导出成功')
  } catch {
    /* 错误已在 request 中提示 */
  }
}



function onSaved() {

  fetchList()

  loadMeta()

}



onMounted(async () => {

  await loadMeta()

  await fetchList()

})

</script>



<style scoped lang="scss">
@import '@/styles/page.scss';

.user-scope-alert {
  margin-bottom: 16px;
}

.role-cell {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  align-items: center;
  min-height: 24px;
}

.role-cell--clickable {
  cursor: pointer;

  &:hover .role-tag {
    border-color: var(--el-color-primary);
    color: var(--el-color-primary);
  }
}

.role-tag--empty {
  border-style: dashed;
}

.role-empty {
  font-size: 13px;
  color: var(--el-text-color-placeholder);
}

.op-forbidden {
  margin-left: 4px;
  font-size: 13px;
  color: var(--el-text-color-placeholder);
}

:deep(.row-protected) {
  --el-table-tr-bg-color: var(--el-fill-color-lighter);
}
</style>

