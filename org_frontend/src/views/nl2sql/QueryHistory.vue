<template>
  <div class="page-container">
    <el-card shadow="never">
      <div class="page-header">
        <h3 class="page-title">查询历史</h3>
        <p class="page-desc">查看 NL2SQL 自然语言查询记录与生成 SQL</p>
      </div>
      <div class="toolbar">
        <el-radio-group v-model="favoriteOnly" @change="onFilterChange">
          <el-radio-button :value="false">全部</el-radio-button>
          <el-radio-button :value="true">收藏</el-radio-button>
        </el-radio-group>
        <el-button @click="fetchList">刷新</el-button>
      </div>
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column prop="question" label="问题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="datasourceName" label="数据源" width="120" />
        <el-table-column prop="modelName" label="模型" width="120" />
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
              {{ row.status === 1 ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="rowCount" label="行数" width="70" align="center" />
        <el-table-column prop="durationMs" label="耗时(ms)" width="90" align="center" />
        <el-table-column prop="createTime" label="时间" width="160" />
        <el-table-column label="收藏" width="70" align="center">
          <template #default="{ row }">
            <el-icon v-if="row.isFavorite" color="#f7ba2a"><StarFilled /></el-icon>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="showSql(row)">SQL</el-button>
            <template v-if="row.status === 1">
              <el-button link @click="nl2sqlApi.history.exportJson(row.id)">JSON</el-button>
              <el-button link @click="nl2sqlApi.history.exportExcel(row.id)">Excel</el-button>
            </template>
            <el-button link @click="toggleFavorite(row)">
              {{ row.isFavorite ? '取消收藏' : '收藏' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        class="pager"
        @current-change="fetchList"
      />
    </el-card>

    <el-dialog v-model="sqlVisible" title="生成 SQL" width="640px">
      <pre class="sql-pre">{{ currentSql }}</pre>
      <p v-if="currentError" class="err">{{ currentError }}</p>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { StarFilled } from '@element-plus/icons-vue'
import { nl2sqlApi } from '@/api/nl2sql'
import type { Nl2sqlHistory } from '@/types/nl2sql'

const list = ref<Nl2sqlHistory[]>([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const sqlVisible = ref(false)
const currentSql = ref('')
const currentError = ref('')
const favoriteOnly = ref(false)

function onFilterChange() {
  page.value = 1
  fetchList()
}

async function fetchList() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: page.value, pageSize: pageSize.value }
    if (favoriteOnly.value) params.is_favorite = true
    const res = await nl2sqlApi.history.list(params)
    list.value = res.data.records
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

function showSql(row: Nl2sqlHistory) {
  currentSql.value = row.generatedSql || '（无）'
  currentError.value = row.status === 0 ? row.errorMsg : ''
  sqlVisible.value = true
}

async function toggleFavorite(row: Nl2sqlHistory) {
  await nl2sqlApi.history.favorite(row.id, !row.isFavorite)
  ElMessage.success('已更新')
  await fetchList()
}

onMounted(fetchList)
</script>

<style scoped lang="scss">
@use '@/styles/page.scss';
.toolbar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}
.pager {
  margin-top: 16px;
  justify-content: flex-end;
}
.sql-pre {
  background: #1e1e1e;
  color: #d4d4d4;
  padding: 12px;
  border-radius: 8px;
  white-space: pre-wrap;
  font-size: 13px;
}
.err {
  color: var(--el-color-danger);
  margin-top: 8px;
}
</style>
