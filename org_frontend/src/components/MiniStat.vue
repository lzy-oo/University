<template>
  <div class="mini-stat" :class="tone">
    <div class="mini-stat-icon" :class="tone">
      <el-icon :size="24"><component :is="iconComponent" /></el-icon>
    </div>
    <div class="mini-stat-body">
      <span class="mini-label">{{ label }}</span>
      <span class="mini-value">{{ value }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { User, CircleCheck, Warning, Key, Setting, Document, DataLine } from '@element-plus/icons-vue'
import type { Component } from 'vue'

const props = withDefaults(defineProps<{
  label: string
  value: number | string
  tone?: '' | 'ok' | 'warn' | 'primary'
  icon?: 'user' | 'check' | 'warn' | 'key' | 'setting' | 'doc' | 'chart'
}>(), {
  tone: '',
  icon: 'chart',
})

const iconMap: Record<string, Component> = {
  user: User,
  check: CircleCheck,
  warn: Warning,
  key: Key,
  setting: Setting,
  doc: Document,
  chart: DataLine,
}

const iconComponent = computed(() => iconMap[props.icon] || DataLine)
</script>
