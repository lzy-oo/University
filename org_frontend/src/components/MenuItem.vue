<template>
  <el-sub-menu
    v-if="isMenuSidebarDirectory(item)"
    :index="menuItemIndex(item)"
    :disabled="isMenuDisabled(item)"
  >
    <template #title>
      <el-icon v-if="item.icon"><component :is="item.icon" /></el-icon>
      <span>{{ item.menuName }}</span>
    </template>
    <MenuItem
      v-for="child in (item.children || []).filter(c => isMenuSidebarVisible(c))"
      :key="child.id"
      :item="child"
    />
  </el-sub-menu>
  <el-menu-item
    v-else
    :index="menuItemIndex(item)"
    :disabled="isMenuDisabled(item)"
  >
    <el-icon v-if="item.icon"><component :is="item.icon" /></el-icon>
    <span>{{ item.menuName }}</span>
  </el-menu-item>
</template>

<script setup lang="ts">
import type { Menu } from '@/types/menu'
import { isMenuSidebarDirectory, isMenuDisabled, menuItemIndex } from '@/utils/menuNav'

defineProps<{ item: Menu }>()
</script>
