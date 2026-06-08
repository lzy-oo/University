<template>
  <div class="menu-icon-picker">
    <div class="picker-main">
      <div class="preview-box" :title="modelValue || '未设置图标'">
        <el-icon v-if="modelValue && isKnownIcon(modelValue)" :size="22">
          <component :is="modelValue" />
        </el-icon>
        <span v-else class="preview-empty">{{ modelValue || '无' }}</span>
      </div>
      <el-input
        :model-value="modelValue"
        placeholder="Element Plus 图标名，如 User"
        clearable
        class="picker-input"
        @update:model-value="emit('update:modelValue', $event || '')"
      />
      <el-button @click="pickerOpen = !pickerOpen">{{ pickerOpen ? '收起' : '选择' }}</el-button>
    </div>
    <div v-show="pickerOpen" class="icon-panel">
      <el-input
        v-model="keyword"
        placeholder="搜索图标"
        clearable
        size="small"
        class="icon-search"
      />
      <div class="icon-grid">
        <button
          v-for="name in filteredIcons"
          :key="name"
          type="button"
          class="icon-item"
          :class="{ active: modelValue === name }"
          :title="name"
          @click="selectIcon(name)"
        >
          <el-icon :size="18"><component :is="name" /></el-icon>
          <span class="icon-label">{{ name }}</span>
        </button>
      </div>
      <el-button v-if="modelValue" link type="danger" size="small" @click="clearIcon">清除图标</el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

const props = defineProps<{ modelValue: string }>()
const emit = defineEmits<{ 'update:modelValue': [v: string] }>()

const pickerOpen = ref(false)
const keyword = ref('')

/** 菜单常用图标 + 全部 Element Plus 图标（去重排序） */
const COMMON_ICONS = [
  'Odometer', 'Setting', 'User', 'UserFilled', 'Menu', 'Lock', 'OfficeBuilding',
  'Document', 'Tools', 'Collection', 'Key', 'Folder', 'Grid', 'List', 'Monitor',
  'DataAnalysis', 'ChatDotRound', 'Bell', 'Calendar', 'Edit', 'Delete', 'Search',
  'Plus', 'Refresh', 'Download', 'Upload', 'Link', 'Share', 'Star', 'Message',
]

const allIconNames = [...new Set([...COMMON_ICONS, ...Object.keys(ElementPlusIconsVue)])].sort()

const iconNameSet = new Set(allIconNames)

function isKnownIcon(name: string) {
  return iconNameSet.has(name)
}

const filteredIcons = computed(() => {
  const k = keyword.value.trim().toLowerCase()
  if (!k) return allIconNames.slice(0, 120)
  return allIconNames.filter((n) => n.toLowerCase().includes(k)).slice(0, 120)
})

function selectIcon(name: string) {
  emit('update:modelValue', name)
  pickerOpen.value = false
  keyword.value = ''
}

function clearIcon() {
  emit('update:modelValue', '')
}
</script>

<style scoped lang="scss">
.menu-icon-picker {
  width: 100%;
}

.picker-main {
  display: flex;
  align-items: center;
  gap: 8px;
}

.preview-box {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--el-border-color);
  border-radius: 6px;
  background: var(--el-fill-color-blank);
  color: var(--el-text-color-primary);
}

.preview-empty {
  font-size: 12px;
  color: var(--el-text-color-placeholder);
}

.picker-input {
  flex: 1;
  min-width: 0;
}

.icon-panel {
  margin-top: 10px;
  padding: 10px;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 6px;
  background: var(--el-fill-color-lighter);
}

.icon-search {
  margin-bottom: 8px;
}

.icon-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 6px;
  max-height: 200px;
  overflow-y: auto;
}

.icon-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  padding: 6px 2px;
  border: 1px solid transparent;
  border-radius: 4px;
  background: var(--el-bg-color);
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s;

  &:hover {
    border-color: var(--el-color-primary-light-5);
    background: var(--el-color-primary-light-9);
  }

  &.active {
    border-color: var(--el-color-primary);
    background: var(--el-color-primary-light-8);
  }
}

.icon-label {
  font-size: 10px;
  color: var(--el-text-color-secondary);
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
