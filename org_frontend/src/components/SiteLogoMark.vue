<template>
  <div class="site-logo-mark" :class="`site-logo-mark--${size}`">
    <img v-if="url" :src="url" alt="" class="site-logo-img" />
    <el-icon v-else :size="iconSize"><OfficeBuilding /></el-icon>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { OfficeBuilding } from '@element-plus/icons-vue'
import { useSiteStore } from '@/store/site'

const props = withDefaults(defineProps<{ size?: 'sm' | 'md' | 'lg' }>(), { size: 'md' })

const siteStore = useSiteStore()
const url = computed(() => siteStore.logoUrl())

const iconSize = computed(() => ({ sm: 22, md: 28, lg: 36 }[props.size]))
</script>

<style scoped lang="scss">
.site-logo-mark {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  overflow: hidden;
  border-radius: 10px;
  background: linear-gradient(135deg, #1677ff, #4096ff);
  color: #fff;
  box-shadow: 0 4px 12px rgba(22, 119, 255, 0.35);

  &--sm {
    width: 40px;
    height: 40px;
    border-radius: 10px;
  }
  &--md {
    width: 48px;
    height: 48px;
  }
  &--lg {
    width: 64px;
    height: 64px;
    border-radius: 14px;
  }
}

.site-logo-mark:has(.site-logo-img) {
  background: transparent;
  box-shadow: none;
}

.site-logo-img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}
</style>
