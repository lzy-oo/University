<template>
  <div class="page-skeleton" :class="'page-skeleton--' + type">
    <el-skeleton animated>
      <template #template>
        <el-skeleton-item variant="h3" class="sk-title" />
        <el-skeleton-item variant="text" class="sk-desc" />
        <div v-if="stats > 0" class="sk-stats">
          <el-skeleton-item
            v-for="i in stats"
            :key="i"
            variant="rect"
            class="sk-stat-item"
          />
        </div>
        <el-skeleton-item variant="rect" class="sk-toolbar" />
        <el-skeleton-item variant="rect" class="sk-table" />
      </template>
    </el-skeleton>
  </div>
</template>

<script setup lang="ts">
withDefaults(defineProps<{
  type?: 'table' | 'tree'
  stats?: number
}>(), {
  type: 'table',
  stats: 4,
})
</script>

<style scoped lang="scss">
.page-skeleton {
  padding: 8px 0 16px;
}

.sk-title {
  width: 36%;
  height: 28px;
  margin-bottom: 10px;
}

.sk-desc {
  width: 55%;
  margin-bottom: 20px;
}

.sk-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 16px;

  @media (max-width: 992px) {
    grid-template-columns: repeat(2, 1fr);
  }
}

.sk-stat-item {
  height: 96px;
  border-radius: 12px;
}

.sk-toolbar {
  height: 56px;
  border-radius: 10px;
  margin-bottom: 16px;
}

.sk-table {
  height: 360px;
  border-radius: 10px;
}

.page-skeleton--tree .sk-stats {
  display: none;
}

.page-skeleton--tree .sk-table {
  height: 420px;
}
</style>
