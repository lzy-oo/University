<template>
  <div class="navbar pro-layout-header">
    <div class="left">
      <el-icon class="collapse-btn" @click="appStore.toggleSidebar">
        <Fold v-if="!appStore.sidebarCollapsed" />
        <Expand v-else />
      </el-icon>
      <el-breadcrumb separator="/">
        <el-breadcrumb-item :to="{ path: homePath }">首页</el-breadcrumb-item>
        <el-breadcrumb-item v-for="item in breadcrumbs" :key="item.path">
          {{ item.meta?.title || item.name }}
        </el-breadcrumb-item>
      </el-breadcrumb>
    </div>
    <div class="right">
      <el-tooltip :content="prefStore.colorMode === 'dark' ? '切换浅色' : '切换深色'" placement="bottom">
        <el-button class="nav-icon-btn" circle @click="prefStore.toggleColorMode">
          <el-icon><component :is="prefStore.colorMode === 'dark' ? Sunny : Moon" /></el-icon>
        </el-button>
      </el-tooltip>
      <el-dropdown trigger="click" @command="onFontCommand">
        <el-button class="nav-icon-btn" circle>
          <el-icon><EditPen /></el-icon>
        </el-button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="default">字体：默认</el-dropdown-item>
            <el-dropdown-item command="large">字体：较大</el-dropdown-item>
            <el-dropdown-item command="xlarge">字体：更大</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
      <NavbarNotification ref="notifyRef" />
      <el-tooltip content="AI 小助手" placement="bottom">
        <el-button class="ai-nav-btn" circle @click="assistantStore.open">
          <el-icon><ChatDotRound /></el-icon>
        </el-button>
      </el-tooltip>
      <el-dropdown trigger="click">
        <div class="user-info">
          <el-avatar :size="34" :src="navAvatarSrc">
            {{ avatarFallback }}
          </el-avatar>
          <div class="user-meta">
            <span class="username">{{ authStore.userInfo?.nickname || authStore.userInfo?.username }}</span>
            <span class="user-role">{{ roleLabel }}</span>
          </div>
          <el-icon class="arrow"><ArrowDown /></el-icon>
        </div>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item @click="$router.push('/profile')">
              <el-icon><User /></el-icon>个人中心
            </el-dropdown-item>
            <el-dropdown-item divided @click="handleLogout">
              <el-icon><SwitchButton /></el-icon>退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ChatDotRound, Moon, Sunny, EditPen } from '@element-plus/icons-vue'
import { useAppStore } from '@/store/app'
import { useAuthStore } from '@/store/auth'
import { useAssistantStore } from '@/store/assistant'
import { usePreferencesStore, type FontSizeKey } from '@/store/preferences'
import { getHomePath } from '@/utils/access'
import { resolveMediaUrl } from '@/utils/media'
import NavbarNotification from '@/components/NavbarNotification.vue'

const route = useRoute()
const appStore = useAppStore()
const authStore = useAuthStore()
const assistantStore = useAssistantStore()
const prefStore = usePreferencesStore()
const notifyRef = ref<InstanceType<typeof NavbarNotification> | null>(null)

function onFontCommand(cmd: string) {
  prefStore.fontSize = cmd as FontSizeKey
  prefStore.savePrefs()
}

const homePath = computed(() => getHomePath())
const breadcrumbs = computed(() => route.matched.filter((r) => r.meta?.title))

const navAvatarSrc = computed(() => resolveMediaUrl(authStore.userInfo?.avatar))

const avatarFallback = computed(() => {
  const name = authStore.userInfo?.nickname || authStore.userInfo?.username || '管'
  return name.charAt(0)
})

/** 顶栏展示角色名称（非写死；张三等为「普通用户」） */
const roleLabel = computed(() => {
  const info = authStore.userInfo
  if (!info) return ''
  const names = info.roleNames
  if (names?.length) return names.join('、')
  const codes = info.roles || []
  if (!codes.length) return '未分配角色'
  const map: Record<string, string> = {
    super_admin: '超级管理员',
    user: '普通用户',
  }
  return codes.map((c) => map[c] || c).join('、')
})

function handleLogout() {
  authStore.logout()
}
</script>

<style scoped lang="scss">
@use '@/styles/variables.scss' as *;

.navbar {
  height: $navbar-height;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  background: $bg-elevated;
  border-bottom: none;
  box-shadow: $shadow-header;
  flex-shrink: 0;
  z-index: 10;

  .left {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .collapse-btn {
    font-size: 18px;
    cursor: pointer;
    color: $text-secondary;
    padding: 6px;
    border-radius: $radius-sm;
    transition: background 0.2s, color 0.2s;

    &:hover {
      background: #f5f5f5;
      color: $primary-color;
    }
  }

  :deep(.el-breadcrumb__inner) {
    font-weight: 400;
    color: $text-tertiary;
  }

  :deep(.el-breadcrumb__item:last-child .el-breadcrumb__inner) {
    color: $text-primary;
    font-weight: 500;
  }

  .right {
    display: flex;
    align-items: center;
    gap: 16px;

    .nav-icon-btn {
      border: 1px solid #e8e8e8;
      background: #fff;
      width: 36px;
      height: 36px;
      &:hover {
        color: $primary-color;
        border-color: $primary-color;
      }
    }

    .ai-nav-btn {
      border: none;
      background: linear-gradient(135deg, $primary-color, #4096ff);
      color: #fff;
      width: 36px;
      height: 36px;

      &:hover {
        opacity: 0.92;
        transform: translateY(-1px);
      }
    }

    .user-info {
      display: flex;
      align-items: center;
      gap: 10px;
      cursor: pointer;
      padding: 4px 8px 4px 4px;
      border-radius: $radius-md;
      transition: background 0.2s;

      &:hover {
        background: #fafafa;
      }

      :deep(.el-avatar) {
        background: linear-gradient(135deg, $primary-color, #69b1ff);
        font-size: 14px;
        font-weight: 600;
      }

      .user-meta {
        display: flex;
        flex-direction: column;
        line-height: 1.25;
      }

      .username {
        font-size: 14px;
        font-weight: 500;
        color: $text-primary;
      }

      .user-role {
        font-size: 11px;
        color: $text-tertiary;
      }

      .arrow {
        color: $text-tertiary;
        font-size: 12px;
      }
    }
  }
}
</style>
