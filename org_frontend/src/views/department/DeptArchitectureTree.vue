<template>
  <div class="dept-architecture">
    <div class="dept-architecture-title">部门架构</div>
    <el-input
      v-model="keyword"
      placeholder="搜索部门"
      clearable
      class="dept-architecture-search"
      @keyup.enter="emitSearch"
      @clear="emitSearch"
    />
    <el-scrollbar class="dept-architecture-scroll">
      <el-tree
        ref="treeRef"
        :data="treeData"
        node-key="key"
        highlight-current
        :expand-on-click-node="false"
        :default-expanded-keys="defaultExpandedKeys"
        :filter-node-method="filterNode"
        @node-click="handleNodeClick"
      >
        <template #default="{ data }">
          <span class="dept-tree-node" :class="{ 'is-virtual': data.virtual }">
            <span class="dept-tree-label">{{ data.label }}</span>
            <span v-if="data.count != null" class="dept-tree-count">{{ data.count }}人</span>
          </span>
        </template>
      </el-tree>
    </el-scrollbar>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import type { ElTree } from 'element-plus'
import type { Department } from '@/types/department'
import { DEPT_UNASSIGNED_KEY, type DeptTreeSelectKey } from './constants'

const props = defineProps<{
  departments: Department[]
  unassignedCount?: number
  selectedKey?: DeptTreeSelectKey | null
}>()

const emit = defineEmits<{
  select: [key: DeptTreeSelectKey]
  search: [keyword: string]
}>()

const keyword = ref('')
const treeRef = ref<InstanceType<typeof ElTree>>()

interface TreeNode {
  key: string
  label: string
  count?: number
  virtual?: boolean
  children?: TreeNode[]
}

function mapDeptNodes(nodes: Department[]): TreeNode[] {
  return nodes.map((d) => ({
    key: String(d.id),
    label: d.deptName,
    count: d.userCount ?? 0,
    children: d.children?.length ? mapDeptNodes(d.children) : undefined,
  }))
}

const treeData = computed<TreeNode[]>(() => {
  const roots = mapDeptNodes(props.departments)
  if ((props.unassignedCount ?? 0) > 0) {
    roots.push({
      key: DEPT_UNASSIGNED_KEY,
      label: '暂无部门',
      count: props.unassignedCount,
      virtual: true,
    })
  }
  return roots
})

const defaultExpandedKeys = computed(() =>
  props.departments.map((d) => String(d.id)).slice(0, 3),
)

function filterNode(value: string, data: TreeNode) {
  if (!value) return true
  return data.label.toLowerCase().includes(value.toLowerCase())
}

function emitSearch() {
  emit('search', keyword.value.trim())
  treeRef.value?.filter(keyword.value.trim())
}

function handleNodeClick(data: TreeNode) {
  const key: DeptTreeSelectKey = data.key === DEPT_UNASSIGNED_KEY ? DEPT_UNASSIGNED_KEY : Number(data.key)
  emit('select', key)
}

watch(
  () => props.selectedKey,
  (key) => {
    if (key == null) return
    treeRef.value?.setCurrentKey(String(key))
  },
)
</script>

<style scoped lang="scss">
.dept-architecture {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 420px;
  border-right: 1px solid var(--el-border-color-lighter);
  padding-right: 16px;
}

.dept-architecture-title {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 12px;
  color: var(--el-text-color-primary);
}

.dept-architecture-search {
  margin-bottom: 12px;
}

.dept-architecture-scroll {
  flex: 1;
  min-height: 0;
}

.dept-tree-node {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  padding-right: 8px;

  &.is-virtual .dept-tree-label {
    color: var(--el-text-color-secondary);
  }
}

.dept-tree-count {
  font-size: 12px;
  color: var(--el-text-color-secondary);
}
</style>
