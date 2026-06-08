<template>
  <div class="app-layout">
    <Sidebar />
    <div class="main-container" :class="{ collapsed: appStore.sidebarCollapsed }">
      <Navbar />
      <TagsView />
      <div class="app-main pro-page-content" :class="{ 'app-main--dashboard': isDashboardPage }">
        <router-view v-slot="{ Component }">
          <transition name="slide-fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </div>
    <AiAssistant v-if="canAiUse" />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/store/app'
import { useAuthStore } from '@/store/auth'
import { usePermission } from '@/composables/usePermission'
import Sidebar from './Sidebar.vue'
import Navbar from './Navbar.vue'
import TagsView from './TagsView.vue'
import AiAssistant from './AiAssistant.vue'

const route = useRoute()
const { canAiUse } = usePermission()
const isDashboardPage = computed(() => route.path === '/dashboard' || route.path.startsWith('/dashboard/'))

const appStore = useAppStore()
const authStore = useAuthStore()

onMounted(() => {
  if (authStore.token) {
    authStore.generateDynamicRoutes()
  }
})
</script>

<style scoped lang="scss">
@use '@/styles/variables.scss' as *;

.app-layout {
  display: flex;
  height: 100%;
  background: $bg-color;
}

.main-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  margin-left: $sidebar-width;
  transition: margin-left 0.28s cubic-bezier(0.4, 0, 0.2, 1);
  min-width: 0;

  &.collapsed {
    margin-left: $sidebar-collapsed-width;
  }
}

.app-main {
  flex: 1;
  overflow-y: auto;
  background: $bg-color;

  &.pro-page-content {
    padding: 24px;
  }

  &--dashboard {
    background: #f0f5ff;
  }
}
</style>
