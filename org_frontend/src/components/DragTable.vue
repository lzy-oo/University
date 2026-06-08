<template>
  <el-table
    :data="tableData"
    row-key="id"
    ref="tableRef"
    v-loading="loading"
    v-bind="$attrs"
  >
    <slot />
  </el-table>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, watch } from 'vue'
import Sortable from 'sortablejs'

interface Props {
  tableData: any[]
  loading?: boolean
  onSortChange?: (sortedData: { id: number; sortOrder: number }[]) => void
}

const props = defineProps<Props>()
const tableRef = ref()

function initSortable() {
  nextTick(() => {
    const el = tableRef.value?.$el?.querySelector('.el-table__body-wrapper tbody')
    if (!el) return
    Sortable.create(el, {
      handle: '.drag-handle',
      animation: 150,
      onEnd: () => {
        const sortedData = props.tableData.map((item, index) => ({
          id: item.id,
          sortOrder: (index + 1) * 10,
        }))
        props.onSortChange?.(sortedData)
      },
    })
  })
}

onMounted(initSortable)
watch(() => props.tableData.length, initSortable)
</script>
