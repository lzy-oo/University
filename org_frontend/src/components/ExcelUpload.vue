<template>
  <div class="excel-upload">
    <el-upload
      :auto-upload="false"
      :show-file-list="false"
      accept=".xlsx,.xls"
      :disabled="uploading"
      :on-change="handleChange"
    >
      <el-button type="primary" :loading="uploading">
        <el-icon><Upload /></el-icon>
        <slot>导入 Excel</slot>
      </el-button>
    </el-upload>
    <el-button text type="primary" :loading="downloading" @click="onDownloadTemplate">
      下载模板
    </el-button>
    <div v-if="result" class="import-result">
      <p class="import-summary">
        总计 {{ result.total }} 条 · 成功 {{ result.success }} 条
        <template v-if="result.created != null">（新增 {{ result.created }} / 更新 {{ result.updated }}）</template>
        · 失败 {{ result.failure }} 条
      </p>
      <el-button
        v-if="result.errors?.length"
        link
        type="danger"
        size="small"
        @click="emit('download-errors', result.errors)"
      >
        下载错误报告
      </el-button>
      <div v-if="result.errors?.length" class="import-errors">
        <p v-for="(err, i) in result.errors.slice(0, 20)" :key="i">
          第 {{ err.row }} 行: {{ err.message }}
        </p>
        <p v-if="result.errors.length > 20" class="more-hint">另有 {{ result.errors.length - 20 }} 条错误，请下载报告查看</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import type { ImportResult } from '@/types/api'

const emit = defineEmits<{
  upload: [file: File]
  'download-template': []
  'download-errors': [errors: ImportResult['errors']]
}>()

const uploading = ref(false)
const downloading = ref(false)
const result = ref<ImportResult | null>(null)

function handleChange(file: { raw?: File } | null) {
  if (!file?.raw) return
  result.value = null
  emit('upload', file.raw)
}

function setResult(res: ImportResult | null) {
  result.value = res
}

function setUploading(v: boolean) {
  uploading.value = v
}

function setDownloading(v: boolean) {
  downloading.value = v
}

function onDownloadTemplate() {
  emit('download-template')
}

defineExpose({ setResult, setUploading, setDownloading })
</script>

<style scoped lang="scss">
.excel-upload {
  display: inline-flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}
.import-result {
  width: 100%;
  margin-top: 8px;
  padding: 10px 12px;
  background: #fafafa;
  border: 1px solid #f0f0f0;
  border-radius: 8px;
  font-size: 12px;
}
.import-summary {
  margin: 0 0 6px;
  color: #595959;
}
.import-errors {
  max-height: 160px;
  overflow-y: auto;
  p {
    margin: 4px 0;
    color: #f56c6c;
    line-height: 1.5;
  }
}
.more-hint {
  color: #909399 !important;
}
</style>
