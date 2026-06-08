<template>
  <div class="table-row-actions">
    <slot name="primary" />
    <el-dropdown v-if="items.length" trigger="click" @command="(cmd: string) => $emit('command', cmd)">
      <el-button link type="primary" class="more-btn">
        更多
        <el-icon class="el-icon--right"><ArrowDown /></el-icon>
      </el-button>
      <template #dropdown>
        <el-dropdown-menu>
          <el-dropdown-item
            v-for="item in items"
            :key="item.command"
            :command="item.command"
            :divided="item.divided"
            :disabled="item.disabled"
          >
            <span :class="{ 'is-danger': item.danger }">{{ item.label }}</span>
          </el-dropdown-item>
        </el-dropdown-menu>
      </template>
    </el-dropdown>
  </div>
</template>

<script setup lang="ts">
import { ArrowDown } from '@element-plus/icons-vue'

export interface ActionItem {
  command: string
  label: string
  danger?: boolean
  divided?: boolean
  disabled?: boolean
}

defineProps<{ items: ActionItem[] }>()
defineEmits<{ command: [cmd: string] }>()
</script>

<style scoped lang="scss">
.table-row-actions {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  flex-wrap: nowrap;
  white-space: nowrap;

  .more-btn {
    padding: 0 4px;
  }
}

:deep(.is-danger) {
  color: #ff4d4f;
}
</style>
