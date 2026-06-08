<template>
  <div class="tags-view pro-tags-view" v-if="visitedViews.length > 0">
    <div
      v-for="item in visitedViews"
      :key="item.path"
      class="tag-item"
      :class="{ active: item.path === route.path }"
      @click="router.push(item.path)"
    >
      <span class="tag-dot" />
      <span class="tag-label">{{ item.meta?.title || '未知' }}</span>
      <el-icon
        v-if="item.path !== homePath"
        class="close-btn"
        @click.stop="closeTag(item)"
      >
        <Close />
      </el-icon>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter, type RouteRecordNormalized } from 'vue-router'
import { getHomePath } from '@/utils/access'

const route = useRoute()
const router = useRouter()
const homePath = computed(() => getHomePath())
const visitedViews = ref<RouteRecordNormalized[]>([])

watch(
  () => route.path,
  (path) => {
    const exist = visitedViews.value.find((v) => v.path === path)
    if (!exist && route.matched[0]?.name !== 'login') {
      visitedViews.value.push(route)
    }
  },
  { immediate: true }
)

function closeTag(item: RouteRecordNormalized) {
  const idx = visitedViews.value.indexOf(item)
  visitedViews.value.splice(idx, 1)
  if (item.path === route.path && visitedViews.value.length > 0) {
    router.push(visitedViews.value[visitedViews.value.length - 1].path)
  }
}
</script>

<style scoped lang="scss">
@use '@/styles/variables.scss' as *;

.tags-view {
  height: $tags-view-height;
  display: flex;
  align-items: center;
  background: $bg-elevated;
  border-bottom: 1px solid $border-color;
  padding: 0 12px;
  gap: 6px;
  overflow-x: auto;
  flex-shrink: 0;

  .tag-item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    border: 1px solid $border-color;
    border-radius: 20px;
    font-size: 12px;
    color: $text-secondary;
    cursor: pointer;
    background: #fafafa;
    transition: all 0.2s;
    white-space: nowrap;

    .tag-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: #d9d9d9;
    }

    &:hover {
      border-color: #91caff;
      color: $primary-color;
    }

    &.active {
      background: #e6f4ff;
      color: $primary-color;
      border-color: #91caff;
      font-weight: 500;

      .tag-dot {
        background: $primary-color;
      }
    }

    .close-btn {
      font-size: 12px;
      margin-left: 2px;
      opacity: 0.6;

      &:hover {
        opacity: 1;
        color: $danger-color;
      }
    }
  }
}
</style>
