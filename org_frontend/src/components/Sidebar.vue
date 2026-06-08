<template>
  <div class="sidebar pro-sidebar" :class="{ collapsed: appStore.sidebarCollapsed }">
    <div class="logo">
      <SiteLogoMark size="sm" />
      <div v-if="!appStore.sidebarCollapsed" class="logo-text">
        <span class="logo-title" :title="siteStore.siteName">{{ siteStore.siteName }}</span>
      </div>
    </div>
    <el-scrollbar class="menu-scroll">
      <el-menu
        :default-active="activeMenu"
        router
        :collapse="appStore.sidebarCollapsed"
        class="sidebar-menu"
      >
        <el-menu-item v-if="showProfileOnly" index="/profile">
          <el-icon><User /></el-icon>
          <span>个人中心</span>
        </el-menu-item>
        <template v-for="item in rootMenus" :key="item.id">
          <template v-if="isMenuSidebarVisible(item)">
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
        </template>
      </el-menu>
    </el-scrollbar>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { User } from '@element-plus/icons-vue'
import SiteLogoMark from '@/components/SiteLogoMark.vue'
import { useAppStore } from '@/store/app'
import { useSiteStore } from '@/store/site'
import { useMenuStore } from '@/store/menu'
import { canViewDashboard } from '@/utils/access'
import { isMenuSidebarVisible, isMenuSidebarDirectory, isMenuDisabled, menuItemIndex } from '@/utils/menuNav'
import MenuItem from './MenuItem.vue'

const route = useRoute()
const appStore = useAppStore()
const siteStore = useSiteStore()
const menuStore = useMenuStore()

const activeMenu = computed(() => route.path)
const showProfileOnly = computed(() => !canViewDashboard())
const rootMenus = computed(() => menuStore.menuTree.filter((m) => isMenuSidebarVisible(m)))
</script>

<style scoped lang="scss">
@use '@/styles/variables.scss' as *;

.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  width: $sidebar-width;
  background: $sidebar-bg;
  overflow: hidden;
  transition: width 0.28s cubic-bezier(0.4, 0, 0.2, 1);
  z-index: 1000;
  display: flex;
  flex-direction: column;

  &.collapsed {
    width: $sidebar-collapsed-width;
  }

  .logo {
    height: 56px;
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0 16px;
    border-bottom: 1px solid $sidebar-border;
    flex-shrink: 0;
  }

  .logo-text {
    display: flex;
    flex-direction: column;
    line-height: 1.25;
    overflow: hidden;
    min-width: 0;
  }

  .logo-title {
    color: $text-primary;
    font-size: 15px;
    font-weight: 700;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .menu-scroll {
    flex: 1;
  }

  :deep(.sidebar-menu) {
    border-right: none;
    background: transparent;
    --el-menu-bg-color: transparent;
    --el-menu-item-height: 44px;

    .el-menu-item.is-disabled,
    .el-sub-menu.is-disabled > .el-sub-menu__title {
      opacity: 0.55;
      cursor: not-allowed;
    }
  }
}

html:not(.dark) .sidebar :deep(.sidebar-menu) {
  --el-menu-text-color: #{$sidebar-text};
  --el-menu-hover-bg-color: #{$sidebar-bg-hover};
  --el-menu-active-color: #{$sidebar-text-active};
}
</style>
