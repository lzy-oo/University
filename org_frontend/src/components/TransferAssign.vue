<template>
  <el-dialog
    :model-value="visible"
    :title="title"
    width="860px"
    destroy-on-close
    @update:model-value="$emit('update:visible', $event)"
    @open="onOpen"
  >
    <el-alert
      v-if="alertText"
      :title="alertText"
      type="info"
      :closable="false"
      show-icon
      class="transfer-alert"
    />
    <div class="transfer-wrap">
      <div class="panel">
        <div class="panel-title">{{ leftTitle }}（{{ leftSelection.length }}/{{ leftData.length }}）</div>
        <el-input v-model="leftFilter" placeholder="搜索" clearable size="small" class="filter-input" />
        <el-table
          ref="leftTableRef"
          :data="filteredLeft"
          height="360"
          @selection-change="(rows: T[]) => (leftSelection = rows)"
        >
          <el-table-column type="selection" width="42" />
          <el-table-column
            v-for="col in columns"
            :key="col.prop"
            :prop="col.prop"
            :label="col.label"
            :min-width="col.minWidth || 100"
          />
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
        <el-input v-model="rightFilter" placeholder="搜索" clearable size="small" class="filter-input" />
        <el-table
          ref="rightTableRef"
          :data="filteredRight"
          height="360"
          @selection-change="(rows: T[]) => (rightSelection = rows)"
        >
          <el-table-column type="selection" width="42" :selectable="rightRowSelectable" />
          <el-table-column
            v-for="col in columns"
            :key="col.prop"
            :prop="col.prop"
            :label="col.label"
            :min-width="col.minWidth || 100"
          />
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

export interface TransferColumn {
  prop: string
  label: string
  minWidth?: number
}

const props = defineProps<{
  visible: boolean
  title: string
  leftTitle?: string
  rightTitle?: string
  columns: TransferColumn[]
  allItems: Record<string, any>[]
  selectedIds: number[]
  rowKey?: string
  submitting?: boolean
  /** 右侧已选列表中不可移除的 ID（如超级管理员账号） */
  lockedIds?: number[]
  alertText?: string
}>()

const emit = defineEmits<{
  'update:visible': [v: boolean]
  confirm: [ids: number[]]
}>()

const rowKey = computed(() => props.rowKey || 'id')
const lockedIdSet = computed(() => new Set(props.lockedIds || []))

function rightRowSelectable(row: Record<string, any>) {
  return !lockedIdSet.value.has(row[rowKey.value] as number)
}
const leftTitle = computed(() => props.leftTitle || '未选')
const rightTitle = computed(() => props.rightTitle || '已选')

const leftFilter = ref('')
const rightFilter = ref('')
const leftSelection = ref<Record<string, any>[]>([])
const rightSelection = ref<Record<string, any>[]>([])
const selectedIds = ref<number[]>([])

const leftData = computed(() =>
  props.allItems.filter((item) => !selectedIds.value.includes(item[rowKey.value] as number))
)
const rightData = computed(() =>
  props.allItems.filter((item) => selectedIds.value.includes(item[rowKey.value] as number))
)

function filterList(list: Record<string, any>[], keyword: string) {
  if (!keyword.trim()) return list
  const k = keyword.toLowerCase()
  return list.filter((item) =>
    props.columns.some((col) => String(item[col.prop] ?? '').toLowerCase().includes(k))
  )
}

const filteredLeft = computed(() => filterList(leftData.value, leftFilter.value))
const filteredRight = computed(() => filterList(rightData.value, rightFilter.value))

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

/** 弹窗打开或父组件异步拉取数据后，同步已选 ID */
watch(
  () => [props.visible, props.selectedIds, props.allItems.length] as const,
  ([visible]) => {
    if (visible) syncSelectedFromProps()
  },
  { deep: true },
)

function addSelected() {
  const ids = leftSelection.value.map((r) => r[rowKey.value] as number)
  selectedIds.value = [...new Set([...selectedIds.value, ...ids])]
  leftSelection.value = []
}

function removeSelected() {
  const removeSet = new Set(rightSelection.value.map((r) => r[rowKey.value] as number))
  if ([...removeSet].some((id) => lockedIdSet.value.has(id))) return
  selectedIds.value = selectedIds.value.filter((id) => !removeSet.has(id))
  rightSelection.value = []
}

function handleConfirm() {
  emit('confirm', selectedIds.value)
}
</script>

<style scoped lang="scss">
.transfer-alert {
  margin-bottom: 12px;
}
.transfer-wrap {
  display: flex;
  gap: 12px;
  align-items: stretch;
}
.panel {
  flex: 1;
  min-width: 0;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  padding: 8px;
}
.panel-title {
  font-size: 13px;
  color: #606266;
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
