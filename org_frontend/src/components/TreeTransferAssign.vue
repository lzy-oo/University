<template>
  <el-dialog
    :model-value="visible"
    :title="title"
    width="860px"
    destroy-on-close
    @update:model-value="$emit('update:visible', $event)"
    @open="onOpen"
  >
    <div v-loading="loading" class="transfer-wrap">
      <div class="panel">
        <div class="panel-title">
          {{ leftTitle }}（{{ leftSelection.length }}/{{ leftTotal }}）
        </div>
        <el-input
          v-model="leftFilter"
          placeholder="搜索"
          clearable
          size="small"
          class="filter-input"
        />
        <el-table
          ref="leftTableRef"
          :data="filteredLeft"
          row-key="id"
          :tree-props="{ children: 'children' }"
          default-expand-all
          height="360"
          @selection-change="(rows: Menu[]) => (leftSelection = rows)"
        >
          <el-table-column type="selection" width="42" />
          <el-table-column prop="menuName" label="菜单名称" min-width="140" show-overflow-tooltip />
          <el-table-column label="类型" width="72" align="center">
            <template #default="{ row }">
              <el-tag :type="typeTagMap[row.menuType]" size="small">{{ typeMap[row.menuType] }}</el-tag>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="actions">
        <el-button type="primary" :disabled="!leftSelection.length" @click="addSelected">
          添加 &gt;
        </el-button>
        <el-button :disabled="!rightSelection.length" @click="removeSelected">
          &lt; 移除
        </el-button>
      </div>

      <div class="panel">
        <div class="panel-title">{{ rightTitle }}（{{ selectedIds.length }}）</div>
        <el-input
          v-model="rightFilter"
          placeholder="搜索"
          clearable
          size="small"
          class="filter-input"
        />
        <el-table
          ref="rightTableRef"
          :data="filteredRight"
          row-key="id"
          :tree-props="{ children: 'children' }"
          default-expand-all
          height="360"
          @selection-change="(rows: Menu[]) => (rightSelection = rows)"
        >
          <el-table-column type="selection" width="42" />
          <el-table-column prop="menuName" label="菜单名称" min-width="140" show-overflow-tooltip />
          <el-table-column label="类型" width="72" align="center">
            <template #default="{ row }">
              <el-tag :type="typeTagMap[row.menuType]" size="small">{{ typeMap[row.menuType] }}</el-tag>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <template #footer>
      <el-button @click="$emit('update:visible', false)">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="handleConfirm">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import {
  flattenTree,
  partitionMenuTree,
  filterMenuTree,
  collectSubtreeIds,
  expandMenuIdsWithAncestors,
} from '@/utils/tree'
import type { Menu } from '@/types/menu'

const props = withDefaults(
  defineProps<{
    visible: boolean
    title: string
    menuTree: Menu[]
    selectedIds: number[]
    loading?: boolean
    submitting?: boolean
    leftTitle?: string
    rightTitle?: string
  }>(),
  {
    leftTitle: '未选菜单',
    rightTitle: '已选菜单',
    loading: false,
    submitting: false,
  }
)

const emit = defineEmits<{
  'update:visible': [v: boolean]
  confirm: [ids: number[]]
}>()

const typeMap: Record<number, string> = { 0: '目录', 1: '菜单', 2: '按钮' }
const typeTagMap: Record<number, string> = { 0: '', 1: 'success', 2: 'info' }

const leftFilter = ref('')
const rightFilter = ref('')
const leftSelection = ref<Menu[]>([])
const rightSelection = ref<Menu[]>([])
const selectedIds = ref<number[]>([])

const flatMenus = computed(() => flattenTree(props.menuTree))

const selectedSet = computed(() => new Set(selectedIds.value))

const partitioned = computed(() => partitionMenuTree(props.menuTree, selectedSet.value))

const filteredLeft = computed(() => filterMenuTree(partitioned.value.left, leftFilter.value))
const filteredRight = computed(() => filterMenuTree(partitioned.value.right, rightFilter.value))

const leftTotal = computed(() => flattenTree(partitioned.value.left).length)

function syncSelectedFromProps() {
  selectedIds.value = [...props.selectedIds]
}

function onOpen() {
  syncSelectedFromProps()
  leftFilter.value = ''
  rightFilter.value = ''
  leftSelection.value = []
  rightSelection.value = []
}

watch(
  () => props.selectedIds,
  () => {
    if (props.visible) syncSelectedFromProps()
  },
  { deep: true }
)

function addSelected() {
  const toAdd = new Set(selectedIds.value)
  for (const row of leftSelection.value) {
    for (const id of collectSubtreeIds(row)) {
      toAdd.add(id)
    }
  }
  selectedIds.value = expandMenuIdsWithAncestors(flatMenus.value, [...toAdd])
  leftSelection.value = []
}

function removeSelected() {
  const toRemove = new Set<number>()
  for (const row of rightSelection.value) {
    for (const id of collectSubtreeIds(row)) {
      toRemove.add(id)
    }
  }
  selectedIds.value = selectedIds.value.filter((id) => !toRemove.has(id))
  rightSelection.value = []
}

function handleConfirm() {
  const ids = expandMenuIdsWithAncestors(flatMenus.value, selectedIds.value)
  emit('confirm', ids)
}
</script>

<style scoped lang="scss">
.transfer-wrap {
  display: flex;
  gap: 12px;
  align-items: stretch;
  min-height: 400px;
}

.panel {
  flex: 1;
  min-width: 0;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 4px;
  padding: 8px;
}

.panel-title {
  font-size: 13px;
  color: var(--el-text-color-regular);
  margin-bottom: 8px;
  font-weight: 500;
}

.filter-input {
  margin-bottom: 8px;
}

.actions {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 10px;
  padding-top: 40px;
}
</style>
