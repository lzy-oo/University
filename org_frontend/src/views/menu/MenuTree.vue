<template>
  <div class="page-container">
    <el-card shadow="never">
      <div class="page-header">
        <h3 class="page-title">菜单管理</h3>
        <p class="page-desc">配置系统侧边栏菜单、路由与权限标识</p>
      </div>
      <PageSkeleton v-if="loading && isFirstLoad" type="tree" :stats="0" />
      <template v-else>
      <div class="toolbar">
        <el-button type="primary" v-permission="'menu:add'" @click="handleAddRoot">新增菜单</el-button>
        <el-button @click="toggleExpand">{{ allExpanded ? '折叠全部' : '展开全部' }}</el-button>
      </div>
      <el-table
        ref="tableRef"
        :data="menuTree"
        row-key="id"
        :tree-props="{ children: 'children' }"
        v-loading="loading && !isFirstLoad"
        stripe
        class="data-table"
        default-expand-all
      >
        <el-table-column prop="menuName" label="菜单名称" min-width="160">
          <template #default="{ row }">
            <span :class="{ 'row-hidden-menu': row.visible === 0 }">{{ row.menuName }}</span>
            <el-tag v-if="row.visible === 0" type="info" size="small" effect="plain" class="hidden-tag">已隐藏</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="路由名称" min-width="120">
          <template #default="{ row }">{{ routeName(row.path) }}</template>
        </el-table-column>
        <el-table-column prop="path" label="路由路径" min-width="140">
          <template #default="{ row }">/{{ row.path }}</template>
        </el-table-column>
        <el-table-column prop="component" label="组件路径" min-width="180" show-overflow-tooltip />
        <el-table-column label="图标" width="130" align="center">
          <template #default="{ row }">
            <div class="icon-cell">
              <el-icon v-if="row.icon" :size="18" class="icon-preview">
                <component :is="row.icon" />
              </el-icon>
              <span v-else class="icon-empty">—</span>
              <el-popover
                :visible="editingIconId === row.id"
                placement="bottom"
                :width="400"
                trigger="manual"
              >
                <template #reference>
                  <el-button
                    link
                    type="primary"
                    size="small"
                    v-permission="'menu:edit'"
                    @click="openIconEdit(row)"
                  >
                    修改
                  </el-button>
                </template>
                <div class="icon-popover">
                  <MenuIconPicker v-model="iconDraft" />
                  <div class="icon-popover-actions">
                    <el-button size="small" @click="closeIconEdit">取消</el-button>
                    <el-button size="small" type="primary" :loading="iconSaving" @click="saveIcon(row)">
                      确定
                    </el-button>
                  </div>
                </div>
              </el-popover>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="menuType" label="类型" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="typeTagMap[row.menuType]" size="small">{{ typeMap[row.menuType] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="隐藏" width="100" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.visible === 0"
              inline-prompt
              active-text="隐"
              inactive-text="显"
              @change="(hidden: boolean) => handleVisibleChange(row, hidden)"
              v-permission="'menu:edit'"
            />
            <div v-if="row.visible === 0" class="col-hint">侧栏不展示</div>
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
              v-permission="'menu:edit'"
            />
            <div v-if="row.status === 0" class="col-hint">侧栏灰显不可点</div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="handleEdit(row)" v-permission="'menu:edit'">编辑</el-button>
            <el-button
              link
              type="primary"
              v-if="row.menuType !== 2"
              @click="handleAddChild(row)"
              v-permission="'menu:add'"
            >
              新增子菜单
            </el-button>
            <el-popconfirm title="确定删除？" @confirm="handleDelete(row.id)" v-permission="'menu:delete'">
              <template #reference><el-button link type="danger">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      </template>
    </el-card>
    <MenuForm v-model:visible="formVisible" :form-data="currentMenu" @saved="syncRefreshAfterChange" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import type { TableInstance } from 'element-plus'
import { ElMessage } from 'element-plus'
import { menuApi } from '@/api/menu'
import { pathToRouteName } from '@/utils/tree'
import { syncMenuNavigation } from '@/utils/menuSync'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { useFirstLoad } from '@/composables/useFirstLoad'
import MenuForm from './MenuForm.vue'
import MenuIconPicker from '@/components/MenuIconPicker.vue'
import type { Menu } from '@/types/menu'

const { isFirstLoad, markLoaded } = useFirstLoad()
const loading = ref(false)
const menuTree = ref<Menu[]>([])
const formVisible = ref(false)
const currentMenu = ref<Partial<Menu>>({})
const allExpanded = ref(true)
const tableRef = ref<TableInstance>()
const editingIconId = ref<number | null>(null)
const iconDraft = ref('')
const iconSaving = ref(false)

const typeMap: Record<number, string> = { 0: '目录', 1: '菜单', 2: '按钮' }
const typeTagMap: Record<number, string> = { 0: '', 1: 'success', 2: 'info' }

function routeName(path?: string) {
  return pathToRouteName(path)
}

async function fetchTree() {
  loading.value = true
  try {
    const res = await menuApi.manageTree()
    menuTree.value = res.data
  } finally {
    loading.value = false
    markLoaded()
  }
}

/** 管理表 + 侧栏/路由一并刷新 */
async function syncRefreshAfterChange() {
  await fetchTree()
  await syncMenuNavigation()
}

function walkToggle(rows: Menu[], expand: boolean) {
  rows.forEach((row) => {
    tableRef.value?.toggleRowExpansion(row, expand)
    if (row.children?.length) walkToggle(row.children, expand)
  })
}

function toggleExpand() {
  allExpanded.value = !allExpanded.value
  walkToggle(menuTree.value, allExpanded.value)
}

function handleAddRoot() {
  currentMenu.value = { parentId: 0 }
  formVisible.value = true
}
function handleAddChild(row: Menu) {
  currentMenu.value = { parentId: row.id }
  formVisible.value = true
}
function handleEdit(row: Menu) {
  currentMenu.value = { ...row, parentId: row.parentId ?? row.parent ?? 0 }
  formVisible.value = true
}
async function handleDelete(id: number) {
  await menuApi.remove(id)
  ElMessage.success('删除成功')
  await syncRefreshAfterChange()
}

async function handleVisibleChange(row: Menu, hidden: boolean) {
  const visible = hidden ? 0 : 1
  try {
    await menuApi.updateVisible(row.id, visible)
    ElMessage.success(hidden ? '已设为隐藏' : '已设为显示')
    await syncRefreshAfterChange()
  } catch {
    await syncRefreshAfterChange()
  }
}

function openIconEdit(row: Menu) {
  editingIconId.value = row.id
  iconDraft.value = row.icon || ''
}

function closeIconEdit() {
  editingIconId.value = null
  iconDraft.value = ''
}

async function saveIcon(row: Menu) {
  iconSaving.value = true
  try {
    await menuApi.update(row.id, { icon: iconDraft.value })
    ElMessage.success('图标已更新')
    closeIconEdit()
    await syncRefreshAfterChange()
  } catch {
    await syncRefreshAfterChange()
  } finally {
    iconSaving.value = false
  }
}

async function handleStatusChange(row: Menu) {
  const next = row.status === 1 ? 0 : 1
  try {
    await menuApi.updateStatus(row.id, next)
    ElMessage.success(next === 1 ? '已启用' : '已禁用')
    await syncRefreshAfterChange()
  } catch {
    await syncRefreshAfterChange()
  }
}

onMounted(fetchTree)
</script>

<style scoped lang="scss">
@import '@/styles/page.scss';

.row-hidden-menu {
  color: var(--el-text-color-secondary);
}

.hidden-tag {
  margin-left: 6px;
  vertical-align: middle;
}

.col-hint {
  margin-top: 4px;
  font-size: 11px;
  color: var(--el-text-color-placeholder);
  line-height: 1.2;
}

.icon-cell {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  flex-wrap: wrap;
}

.icon-preview {
  color: var(--el-text-color-regular);
}

.icon-empty {
  color: var(--el-text-color-placeholder);
  font-size: 13px;
}

.icon-popover-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 10px;
}
</style>
