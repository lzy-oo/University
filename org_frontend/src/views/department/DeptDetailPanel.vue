<template>
  <div class="dept-detail-panel">
    <template v-if="isUnassigned">
      <div class="dept-detail-header">
        <div class="dept-detail-title">
          <h4>暂无部门</h4>
          <el-tag type="info" size="small">虚拟节点</el-tag>
        </div>
      </div>
      <p class="dept-detail-desc">以下用户尚未分配组织部门，可在用户管理中为其指定部门，或将用户添加到具体部门。</p>
      <DeptMembersTab
        :dept-id="null"
        is-unassigned
        :can-manage="false"
        @changed="$emit('changed')"
      />
    </template>

    <template v-else-if="deptId">
      <div class="dept-detail-header">
        <div class="dept-detail-title">
          <h4>{{ dept?.deptName || '加载中…' }}</h4>
          <el-tag v-if="dept" :type="dept.status === 1 ? 'success' : 'info'" size="small">
            {{ dept.status === 1 ? '启用' : '禁用' }}
          </el-tag>
        </div>
        <el-button v-if="canEditInfo" type="primary" plain @click="$emit('edit')">
          <el-icon><Edit /></el-icon>
          编辑部门
        </el-button>
      </div>

      <el-tabs v-model="activeTab" class="dept-detail-tabs">
        <el-tab-pane label="部门信息" name="info">
          <DeptInfoTab
            :dept="dept"
            :loading="loading"
            :can-edit="canEditInfo"
            @changed="onInfoChanged"
          />
        </el-tab-pane>
        <el-tab-pane label="部门成员" name="members">
          <DeptMembersTab
            :dept-id="deptId"
            :can-manage="canManageMembers"
            @changed="$emit('changed')"
          />
        </el-tab-pane>
        <el-tab-pane label="管理员" name="admins">
          <DeptAdminsTab
            :dept-id="deptId"
            :can-manage="canManageAdmins"
            @changed="$emit('changed')"
          />
        </el-tab-pane>
        <el-tab-pane label="加入申请" name="join">
          <DeptJoinRequestsTab
            :dept-id="deptId"
            :can-manage="canApproveJoin"
            @changed="$emit('changed')"
          />
        </el-tab-pane>
      </el-tabs>
    </template>

    <el-empty v-else description="请在左侧选择部门" class="dept-detail-empty" />
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { Edit } from '@element-plus/icons-vue'
import { departmentApi } from '@/api/department'
import type { Department } from '@/types/department'
import DeptInfoTab from './DeptInfoTab.vue'
import DeptMembersTab from './DeptMembersTab.vue'
import DeptAdminsTab from './DeptAdminsTab.vue'
import DeptJoinRequestsTab from './DeptJoinRequestsTab.vue'

const props = defineProps<{
  deptId: number | null
  isUnassigned?: boolean
  canEditInfo?: boolean
  canManageMembers?: boolean
  canManageAdmins?: boolean
  canApproveJoin?: boolean
}>()

const emit = defineEmits<{ edit: []; changed: [] }>()

function onInfoChanged() {
  loadDetail()
  emit('changed')
}

const activeTab = ref('info')
const loading = ref(false)
const dept = ref<Department | null>(null)

async function loadDetail() {
  if (!props.deptId || props.isUnassigned) {
    dept.value = null
    return
  }
  loading.value = true
  try {
    const res = await departmentApi.detail(props.deptId)
    dept.value = res.data
  } finally {
    loading.value = false
  }
}

watch(
  () => [props.deptId, props.isUnassigned] as const,
  () => {
    activeTab.value = 'info'
    loadDetail()
  },
  { immediate: true },
)

defineExpose({ reload: loadDetail })
</script>

<style scoped lang="scss">
.dept-detail-panel {
  flex: 1;
  min-width: 0;
  padding-left: 20px;
  display: flex;
  flex-direction: column;
  min-height: 420px;
}

.dept-detail-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
  gap: 12px;
}

.dept-detail-title {
  display: flex;
  align-items: center;
  gap: 10px;

  h4 {
    margin: 0;
    font-size: 18px;
    font-weight: 600;
  }
}

.dept-detail-desc {
  margin: 0 0 16px;
  font-size: 13px;
  color: var(--el-text-color-secondary);
}

.dept-detail-tabs {
  flex: 1;
}

.dept-detail-empty {
  flex: 1;
  justify-content: center;
}
</style>
