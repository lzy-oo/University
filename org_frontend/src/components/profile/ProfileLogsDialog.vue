<template>
  <el-dialog
    :model-value="visible"
    :title="title"
    width="720px"
    destroy-on-close
    @update:model-value="$emit('update:visible', $event)"
    @open="load"
  >
    <el-table :data="list" v-loading="loading" max-height="400" stripe>
      <el-table-column prop="createTime" label="时间" width="170" />
      <el-table-column prop="module" label="模块" width="100" />
      <el-table-column prop="operation" label="操作" width="80" />
      <el-table-column prop="requestUrl" label="请求" min-width="180" show-overflow-tooltip />
      <el-table-column prop="ip" label="IP" width="120" />
      <el-table-column prop="status" label="结果" width="70" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
            {{ row.status === 1 ? '成功' : '失败' }}
          </el-tag>
        </template>
      </el-table-column>
    </el-table>
    <el-empty v-if="!loading && !list.length" description="暂无记录" />
    <template #footer>
      <el-button @click="$emit('update:visible', false)">关闭</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { userApi } from '@/api/user'
import type { OperationLog } from '@/types/log'

const props = defineProps<{ visible: boolean; title: string; filter?: 'all' | 'login' }>()
defineEmits<{ 'update:visible': [v: boolean] }>()

const loading = ref(false)
const list = ref<OperationLog[]>([])

async function load() {
  loading.value = true
  try {
    const res = await userApi.profileLogs()
    let rows = res.data || []
    if (props.filter === 'login') {
      rows = rows.filter(
        (r) => r.requestUrl?.includes('/login') || r.operation?.includes('登录')
      )
    }
    list.value = rows
  } finally {
    loading.value = false
  }
}
</script>
