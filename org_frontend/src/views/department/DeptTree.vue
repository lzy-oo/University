<template>
  <div class="page-container dept-management">
    <el-card shadow="never">
      <div class="page-header dept-page-header">
        <div>
          <h3 class="page-title">部门管理</h3>
          <p class="page-desc">管理组织架构、部门成员与权限</p>
        </div>
        <el-button type="primary" v-permission="'dept:add'" @click="handleAddRoot">
          + 新增部门
        </el-button>
      </div>

      <PageSkeleton v-if="loading && isFirstLoad" type="tree" :stats="4" />
      <template v-else>
        <el-alert
          v-if="stats?.scoped"
          type="info"
          :closable="false"
          show-icon
          class="dept-scope-alert"
          title="数据范围"
          description="当前仅展示您作为负责人、管理员或成员所在部门及其下级，无法查看或操作组织内其他部门。"
        />

        <el-row :gutter="12" class="stat-row">
          <el-col :xs="12" :sm="6">
            <MiniStat label="部门总数" :value="stats?.total ?? 0" icon="chart" />
          </el-col>
          <el-col :xs="12" :sm="6">
            <MiniStat label="启用部门" :value="stats?.enabled ?? 0" tone="ok" icon="check" />
          </el-col>
          <el-col :xs="12" :sm="6">
            <MiniStat label="禁用部门" :value="stats?.disabled ?? 0" tone="warn" icon="warn" />
          </el-col>
          <el-col :xs="12" :sm="6">
            <MiniStat label="已分配人员" :value="stats?.userCount ?? 0" icon="user" />
          </el-col>
        </el-row>

        <div v-loading="loading && !isFirstLoad" class="dept-layout">
          <div class="dept-layout-left">
            <DeptArchitectureTree
              :departments="deptTree"
              :unassigned-count="stats?.unassignedCount ?? 0"
              :selected-key="selectedKey"
              @select="handleSelect"
              @search="handleTreeSearch"
            />
          </div>
          <DeptDetailPanel
            ref="detailRef"
            :dept-id="selectedDeptId"
            :is-unassigned="isUnassignedSelected"
            :can-edit-info="canDeptEdit"
            :can-manage-members="canDeptMemberEdit"
            :can-manage-admins="canDeptAdminEdit"
            :can-approve-join="canDeptJoinApprove"
            @edit="handleEditSelected"
            @changed="onChanged"
          />
        </div>
      </template>
    </el-card>

    <DeptForm v-model:visible="formVisible" :form-data="currentDept" @saved="onSaved" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { departmentApi } from '@/api/department'
import { usePermission } from '@/composables/usePermission'
import MiniStat from '@/components/MiniStat.vue'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { useFirstLoad } from '@/composables/useFirstLoad'
import DeptForm from './DeptForm.vue'
import DeptArchitectureTree from './DeptArchitectureTree.vue'
import DeptDetailPanel from './DeptDetailPanel.vue'
import { DEPT_UNASSIGNED_KEY, isUnassignedKey, type DeptTreeSelectKey } from './constants'
import type { Department, DeptStats } from '@/types/department'

const {
  canDeptEdit,
  canDeptMemberEdit,
  canDeptAdminEdit,
  canDeptJoinApprove,
} = usePermission()

const { isFirstLoad, markLoaded } = useFirstLoad()
const loading = ref(false)
const deptTree = ref<Department[]>([])
const stats = ref<DeptStats | null>(null)
const formVisible = ref(false)
const currentDept = ref<Partial<Department>>({})
const selectedKey = ref<DeptTreeSelectKey | null>(null)
const detailRef = ref<InstanceType<typeof DeptDetailPanel>>()
const treeSearch = ref('')

const isUnassignedSelected = computed(() => isUnassignedKey(selectedKey.value))
const selectedDeptId = computed(() =>
  isUnassignedSelected.value || selectedKey.value == null ? null : selectedKey.value,
)

async function loadStats() {
  try {
    const res = await departmentApi.stats()
    stats.value = res.data
  } catch {
    /* ignore */
  }
}

async function fetchTree() {
  loading.value = true
  try {
    const res = await departmentApi.tree({
      all: 1,
      search: treeSearch.value || undefined,
    })
    deptTree.value = res.data
    if (selectedKey.value && !isUnassignedKey(selectedKey.value)) {
      const exists = findDept(deptTree.value, selectedKey.value)
      if (!exists) selectedKey.value = null
    }
  } finally {
    loading.value = false
    markLoaded()
  }
}

function findDept(nodes: Department[], id: number): Department | null {
  for (const n of nodes) {
    if (n.id === id) return n
    if (n.children?.length) {
      const sub = findDept(n.children, id)
      if (sub) return sub
    }
  }
  return null
}

function handleTreeSearch(keyword: string) {
  treeSearch.value = keyword
  fetchTree()
}

function handleSelect(key: DeptTreeSelectKey) {
  selectedKey.value = key
}

function handleAddRoot() {
  currentDept.value = { parentId: null }
  formVisible.value = true
}

function handleEditSelected() {
  if (!selectedDeptId.value) return
  const row = findDept(deptTree.value, selectedDeptId.value)
  if (!row) return
  currentDept.value = { ...row, parentId: row.parentId ?? row.parent ?? null }
  formVisible.value = true
}

function onSaved() {
  onChanged()
}

function onChanged() {
  fetchTree()
  loadStats()
  detailRef.value?.reload()
}

onMounted(async () => {
  await Promise.all([loadStats(), fetchTree()])
  if (deptTree.value.length && selectedKey.value == null) {
    selectedKey.value = deptTree.value[0].id
  } else if ((stats.value?.unassignedCount ?? 0) > 0 && !deptTree.value.length) {
    selectedKey.value = DEPT_UNASSIGNED_KEY
  }
})
</script>

<style scoped lang="scss">
@import '@/styles/page.scss';

.dept-page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.dept-scope-alert {
  margin-bottom: 16px;
}

.stat-row {
  margin-bottom: 16px;
}

.dept-layout {
  display: flex;
  gap: 0;
  min-height: 480px;
  padding: 16px 20px;
  background: var(--el-fill-color-blank);
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 8px;
}

.dept-layout-left {
  width: 280px;
  flex-shrink: 0;
}
</style>
