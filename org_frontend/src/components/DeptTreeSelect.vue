<template>
  <div class="dept-tree-select" :style="{ width: '100%' }">
  <el-popover
    v-model:visible="popoverVisible"
    placement="bottom-start"
    :width="popoverWidth"
    trigger="click"
    :disabled="disabled"
    popper-class="dept-tree-select-popper"
    @show="onPopoverShow"
  >
    <template #reference>
      <div
        class="dept-tree-select-trigger"
        :class="{
          'is-disabled': disabled,
          'is-focus': popoverVisible,
          'is-empty': !displayLabel,
        }"
      >
        <span v-if="displayLabel" class="dept-tree-select-label">{{ displayLabel }}</span>
        <span v-else class="dept-tree-select-placeholder">{{ placeholder }}</span>
        <span class="dept-tree-select-suffix">
          <el-icon
            v-if="clearable && modelValue != null && modelValue !== '' && !disabled"
            class="dept-tree-select-clear"
            @click.stop="handleClear"
          >
            <CircleClose />
          </el-icon>
          <el-icon class="dept-tree-select-arrow" :class="{ 'is-reverse': popoverVisible }">
            <ArrowDown />
          </el-icon>
        </span>
      </div>
    </template>

    <div class="dept-tree-select-panel">
      <el-input
        v-model="filterText"
        placeholder="搜索部门名称或负责人"
        clearable
        size="small"
        class="dept-tree-select-search"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>
      <el-table
        ref="tableRef"
        :data="displayTree"
        row-key="id"
        :tree-props="{ children: 'children' }"
        default-expand-all
        :max-height="tableMaxHeight"
        highlight-current-row
        size="small"
        class="dept-tree-select-table"
        empty-text="暂无部门"
        @row-click="handleRowClick"
      >
        <el-table-column prop="deptName" label="部门名称" min-width="140" show-overflow-tooltip />
        <el-table-column label="上级部门" width="100" show-overflow-tooltip>
          <template #default="{ row }">{{ row.parentName || '—' }}</template>
        </el-table-column>
        <el-table-column label="负责人" width="72" show-overflow-tooltip>
          <template #default="{ row }">{{ row.leaderName || '—' }}</template>
        </el-table-column>
        <el-table-column prop="userCount" label="人数" width="52" align="center">
          <template #default="{ row }">{{ row.userCount ?? 0 }}</template>
        </el-table-column>
        <el-table-column v-if="showStatus" label="状态" width="64" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small" effect="plain">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </el-popover>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, nextTick } from 'vue'
import { ArrowDown, CircleClose, Search } from '@element-plus/icons-vue'
import type { Department } from '@/types/department'
import type { ElTable } from 'element-plus'

const props = withDefaults(
  defineProps<{
    modelValue?: number | null
    data?: Department[]
    placeholder?: string
    clearable?: boolean
    disabled?: boolean
    /** 编辑部门时排除自身及子节点，避免选为上级 */
    excludeSubtreeOf?: number | null
    /** 下拉面板宽度 */
    popoverWidth?: number
    tableMaxHeight?: number
    /** 是否显示状态列（管理端完整树） */
    showStatus?: boolean
  }>(),
  {
    modelValue: null,
    data: () => [],
    placeholder: '请选择部门',
    clearable: true,
    disabled: false,
    excludeSubtreeOf: null,
    popoverWidth: 520,
    tableMaxHeight: 280,
    showStatus: false,
  }
)

const emit = defineEmits<{
  'update:modelValue': [v: number | null]
  change: [v: number | null]
}>()

const popoverVisible = ref(false)
const filterText = ref('')
const tableRef = ref<InstanceType<typeof ElTable>>()

function collectSubtreeIds(nodes: Department[], rootId: number): Set<number> {
  const exclude = new Set<number>()
  const find = (list: Department[]): Department | null => {
    for (const n of list) {
      if (n.id === rootId) return n
      const sub = find(n.children || [])
      if (sub) return sub
    }
    return null
  }
  const walk = (node: Department) => {
    exclude.add(node.id)
    node.children?.forEach(walk)
  }
  const root = find(nodes)
  if (root) walk(root)
  return exclude
}

function filterExcluded(nodes: Department[], exclude: Set<number>): Department[] {
  return nodes
    .filter((n) => !exclude.has(n.id))
    .map((n) => ({
      ...n,
      children: filterExcluded(n.children || [], exclude),
    }))
}

function filterByKeyword(nodes: Department[], keyword: string): Department[] {
  const kw = keyword.trim().toLowerCase()
  if (!kw) return nodes
  const walk = (list: Department[]): Department[] => {
    const result: Department[] = []
    for (const n of list) {
      const children = walk(n.children || [])
      const match =
        n.deptName.toLowerCase().includes(kw) ||
        (n.leaderName || '').toLowerCase().includes(kw) ||
        (n.leaderUsername || '').toLowerCase().includes(kw) ||
        (n.parentName || '').toLowerCase().includes(kw)
      if (match || children.length) {
        result.push({ ...n, children })
      }
    }
    return result
  }
  return walk(nodes)
}

const baseTree = computed(() => {
  let tree = props.data || []
  if (props.excludeSubtreeOf) {
    const exclude = collectSubtreeIds(tree, props.excludeSubtreeOf)
    tree = filterExcluded(tree, exclude)
  }
  return tree
})

const displayTree = computed(() => filterByKeyword(baseTree.value, filterText.value))

function findNode(nodes: Department[], id: number): Department | null {
  for (const n of nodes) {
    if (n.id === id) return n
    const sub = findNode(n.children || [], id)
    if (sub) return sub
  }
  return null
}

function buildPath(nodes: Department[], id: number, path: string[] = []): string | null {
  for (const n of nodes) {
    const current = [...path, n.deptName]
    if (n.id === id) return current.join(' / ')
    const sub = buildPath(n.children || [], id, current)
    if (sub) return sub
  }
  return null
}

const displayLabel = computed(() => {
  if (props.modelValue == null || props.modelValue === '') return ''
  return buildPath(props.data || [], props.modelValue) || findNode(props.data || [], props.modelValue)?.deptName || ''
})

function handleRowClick(row: Department) {
  emit('update:modelValue', row.id)
  emit('change', row.id)
  popoverVisible.value = false
}

function handleClear() {
  emit('update:modelValue', null)
  emit('change', null)
}

function onPopoverShow() {
  filterText.value = ''
  nextTick(() => {
    if (props.modelValue == null) return
    const row = findNode(displayTree.value, props.modelValue)
    if (row) tableRef.value?.setCurrentRow(row)
  })
}

watch(popoverVisible, (open) => {
  if (!open) filterText.value = ''
})
</script>

<style scoped lang="scss">
.dept-tree-select-trigger {
  display: flex;
  align-items: center;
  width: 100%;
  min-height: 32px;
  padding: 0 11px;
  font-size: 14px;
  line-height: 32px;
  color: var(--el-text-color-regular);
  cursor: pointer;
  background: var(--el-fill-color-blank);
  border: 1px solid var(--el-border-color);
  border-radius: var(--el-border-radius-base);
  box-sizing: border-box;
  transition: border-color 0.2s;

  &:hover:not(.is-disabled) {
    border-color: var(--el-border-color-hover);
  }

  &.is-focus:not(.is-disabled) {
    border-color: var(--el-color-primary);
  }

  &.is-disabled {
    color: var(--el-disabled-text-color);
    cursor: not-allowed;
    background: var(--el-fill-color-light);
  }
}

.dept-tree-select-label {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.dept-tree-select-placeholder {
  flex: 1;
  color: var(--el-text-color-placeholder);
}

.dept-tree-select-suffix {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: 4px;
  margin-left: 8px;
  color: var(--el-text-color-placeholder);
}

.dept-tree-select-clear:hover {
  color: var(--el-text-color-secondary);
}

.dept-tree-select-arrow {
  transition: transform 0.2s;

  &.is-reverse {
    transform: rotate(180deg);
  }
}

.dept-tree-select-panel {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.dept-tree-select-search {
  width: 100%;
}

.dept-tree-select-table {
  width: 100%;
  cursor: pointer;

  :deep(.el-table__row) {
    cursor: pointer;
  }
}
</style>

<style lang="scss">
.dept-tree-select-popper {
  padding: 10px 12px !important;
}
</style>
