<template>
  <div class="page-container">
    <el-card shadow="never">
      <div class="page-header">
        <h3 class="page-title">模型配置</h3>
        <p class="page-desc">配置远程 API 或本地 Ollama，供 NL2SQL 自然语言转 SQL</p>
      </div>
      <div class="toolbar">
        <el-button type="primary" v-permission="'nl2sql:model'" @click="openForm()">新增模型</el-button>
        <el-button v-permission="'nl2sql:model'" @click="applyPreset('deepseek')">DeepSeek 预设</el-button>
        <el-button v-permission="'nl2sql:model'" @click="applyPreset('ollama')">Ollama 预设</el-button>
        <el-button @click="fetchList">刷新</el-button>
      </div>
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column prop="modelName" label="模型名称" min-width="140" />
        <el-table-column prop="provider" label="提供商" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ row.provider === 'ollama' ? '本地Ollama' : '远程API' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="apiBase" label="API地址" min-width="200" show-overflow-tooltip />
        <el-table-column label="API Key" width="90" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.provider === 'remote'" :type="row.hasApiKey ? 'success' : 'danger'" size="small">
              {{ row.hasApiKey ? '已配置' : '未配置' }}
            </el-tag>
            <span v-else class="text-muted">—</span>
          </template>
        </el-table-column>
        <el-table-column prop="temperature" label="温度" width="70" align="center" />
        <el-table-column prop="maxTokens" label="Max Token" width="100" align="center" />
        <el-table-column label="默认" width="70" align="center">
          <template #default="{ row }">
            <el-icon v-if="row.isDefault" color="#f7ba2a"><StarFilled /></el-icon>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.status === 1"
              @change="(v: boolean) => toggleStatus(row, v)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="300" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openForm(row)">编辑</el-button>
            <el-button link @click="handleTest(row)">测试</el-button>
            <el-button
              size="small"
              :type="row.isDefault ? 'warning' : 'primary'"
              :plain="!row.isDefault"
              :disabled="row.isDefault"
              @click="handleDefault(row)"
            >
              {{ row.isDefault ? '当前默认' : '设为默认' }}
            </el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog
      v-model="formVisible"
      :title="form.id ? '编辑模型' : '新增模型'"
      width="520px"
      append-to-body
      :close-on-click-modal="false"
      @opened="focusModelName"
    >
      <el-form :key="formDialogKey" :model="form" label-width="100px" autocomplete="off">
        <el-form-item label="模型名称" required>
          <el-input
            ref="modelNameInputRef"
            v-model="form.modelName"
            placeholder="如 deepseek-chat、qwen-max"
            autocomplete="off"
          />
        </el-form-item>
        <el-form-item label="提供商">
          <el-select v-model="form.provider" style="width: 100%;">
            <el-option label="远程 API" value="remote" />
            <el-option label="本地 Ollama" value="ollama" />
          </el-select>
        </el-form-item>
        <el-form-item label="API 地址">
          <el-input v-model="form.apiBase" placeholder="http://localhost:11434 或兼容接口 URL" />
        </el-form-item>
        <el-form-item label="API Key">
          <el-input
            v-model="form.apiKey"
            type="password"
            show-password
            name="nl2sql-model-api-key"
            autocomplete="new-password"
            :placeholder="form.id ? '留空则不修改已保存的 Key' : '请手动粘贴 sk- 开头的 Key'"
          />
          <div v-if="!form.id" class="field-hint field-hint-warn">
            若框内出现圆点但未手动粘贴，多为浏览器自动填充，系统无法识别。请清空后从
            <a href="https://platform.deepseek.com" target="_blank" rel="noopener">DeepSeek 控制台</a>
            复制 Key 再粘贴
          </div>
          <div v-else-if="editingHasKey" class="field-hint">
            当前已保存 Key（留空不修改）。若测试/查询仍报 401，请重新粘贴 Key 后点「保存并测试」
          </div>
        </el-form-item>
        <el-form-item label="温度">
          <el-input-number v-model="form.temperature" :min="0" :max="2" :step="0.1" />
        </el-form-item>
        <el-form-item label="Max Token">
          <el-input-number v-model="form.maxTokens" :min="256" :max="32000" :step="256" />
        </el-form-item>
        <el-form-item label="默认模型">
          <el-button
            :type="form.isDefault ? 'warning' : 'default'"
            plain
            @click="form.isDefault = !form.isDefault"
          >
            {{ form.isDefault ? '已设为默认模型' : '设为默认模型' }}
          </el-button>
          <span class="field-hint-inline">保存后，自然语言查询将优先选用此模型</span>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveForm(false)">保存</el-button>
        <el-button
          v-if="form.provider === 'remote'"
          type="success"
          :loading="saving"
          @click="saveForm(true)"
        >
          保存并测试
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { StarFilled } from '@element-plus/icons-vue'
import type { InputInstance } from 'element-plus'
import { nl2sqlApi } from '@/api/nl2sql'
import type { Nl2sqlModel, Nl2sqlModelForm } from '@/types/nl2sql'

const list = ref<Nl2sqlModel[]>([])
const loading = ref(false)
const saving = ref(false)
const formVisible = ref(false)
const formDialogKey = ref(0)
const editingHasKey = ref(false)
const modelNameInputRef = ref<InputInstance>()
const form = reactive<Nl2sqlModelForm & { id?: number }>({
  modelName: '',
  provider: 'remote',
  apiBase: '',
  apiKey: '',
  modelPurpose: 'chat',
  temperature: 0.1,
  maxTokens: 2000,
  isDefault: false,
  status: 1,
  remark: '',
})

async function fetchList() {
  loading.value = true
  try {
    const res = await nl2sqlApi.model.list({ page: 1, pageSize: 100 })
    list.value = res.data.records
  } finally {
    loading.value = false
  }
}

const PRESETS = {
  deepseek: {
    modelName: 'deepseek-chat',
    provider: 'remote',
    apiBase: 'https://api.deepseek.com',
    temperature: 0.1,
    maxTokens: 2000,
    remark: 'DeepSeek 远程 API，请填写 API Key',
  },
  ollama: {
    modelName: 'deepseek-r1:1.5b',
    provider: 'ollama',
    apiBase: 'http://localhost:11434',
    temperature: 0.1,
    maxTokens: 2000,
    remark: '本地 Ollama，需先 ollama pull 对应模型',
  },
} as const

function resetFormState(row?: Nl2sqlModel) {
  formDialogKey.value += 1
  if (row) {
    editingHasKey.value = !!row.hasApiKey
    Object.assign(form, {
      id: row.id,
      modelName: row.modelName,
      provider: row.provider,
      apiBase: row.apiBase,
      apiKey: '',
      modelPurpose: row.modelPurpose,
      temperature: row.temperature,
      maxTokens: row.maxTokens,
      isDefault: row.isDefault,
      status: row.status,
      remark: row.remark,
    })
    return
  }
  editingHasKey.value = false
  Object.assign(form, {
    id: undefined,
    modelName: '',
    provider: 'remote',
    apiBase: 'https://api.deepseek.com',
    apiKey: '',
    modelPurpose: 'chat',
    temperature: 0.1,
    maxTokens: 2000,
    isDefault: false,
    status: 1,
    remark: '',
  })
}

async function focusModelName() {
  await nextTick()
  modelNameInputRef.value?.focus()
}

function applyPreset(key: keyof typeof PRESETS) {
  const preset = PRESETS[key]
  const existing = list.value.find((m) => m.modelName === preset.modelName)
  if (existing) {
    resetFormState(existing)
    form.apiBase = preset.apiBase
    form.remark = preset.remark
    formVisible.value = true
    ElMessage.info(`已打开已有模型「${existing.modelName}」，请重新粘贴 API Key 后保存并测试`)
    return
  }
  resetFormState()
  Object.assign(form, {
    modelName: preset.modelName,
    provider: preset.provider,
    apiBase: preset.apiBase,
    temperature: preset.temperature,
    maxTokens: preset.maxTokens,
    remark: preset.remark,
  })
  formVisible.value = true
}

function openForm(row?: Nl2sqlModel) {
  resetFormState(row)
  formVisible.value = true
}

function buildPayload() {
  const payload: Record<string, unknown> = { ...form }
  delete payload.id
  const trimmedKey = (form.apiKey || '').trim()
  if (trimmedKey) {
    payload.apiKey = trimmedKey
  } else {
    delete payload.apiKey
  }
  return payload
}

async function saveForm(andTest = false) {
  if (!form.modelName.trim()) {
    ElMessage.warning('请填写模型名称')
    return
  }
  const trimmedKey = (form.apiKey || '').trim()
  const needKey = form.provider === 'remote' && (!form.id || !editingHasKey.value)
  if (needKey && !trimmedKey) {
    ElMessage.warning(
      '远程 API 需手动粘贴 API Key。若输入框有圆点但未粘贴，请先清空再粘贴 sk- 开头的 Key',
    )
    return
  }
  if (andTest && form.provider === 'remote' && !trimmedKey && !editingHasKey.value) {
    ElMessage.warning('保存并测试需要先填写 API Key')
    return
  }
  saving.value = true
  try {
    const payload = buildPayload()
    let savedId = form.id
    if (form.id) {
      await nl2sqlApi.model.update(form.id, payload)
    } else {
      const res = await nl2sqlApi.model.create(payload as typeof form)
      savedId = res.data.id
    }
    await fetchList()
    const saved = list.value.find((m) => m.id === savedId)
    if (andTest || (trimmedKey && form.provider === 'remote')) {
      const testRes = await nl2sqlApi.model.test(savedId!)
      if (testRes.data?.ok) {
        ElMessage.success('保存成功，API Key 有效，连接正常')
        formVisible.value = false
      } else {
        ElMessage.error(testRes.message || '已保存，但 API Key 无效，请检查 Key 是否正确')
      }
      return
    }
    if (saved?.provider === 'remote' && !saved.hasApiKey) {
      ElMessage.warning('保存成功，但 API Key 仍未配置，查询时会失败')
    } else {
      ElMessage.success('保存成功')
    }
    formVisible.value = false
  } finally {
    saving.value = false
  }
}

async function handleTest(row: Nl2sqlModel) {
  const res = await nl2sqlApi.model.test(row.id)
  const ok = res.data?.ok
  const msg = res.message || (ok ? '连接成功' : '连接失败')
  ElMessage[ok ? 'success' : 'error'](ok ? msg : `${msg}。请编辑模型重新填写 API Key`)
}

async function handleDefault(row: Nl2sqlModel) {
  await nl2sqlApi.model.setDefault(row.id)
  ElMessage.success('已设为默认')
  await fetchList()
}

async function toggleStatus(row: Nl2sqlModel, on: boolean) {
  await nl2sqlApi.model.update(row.id, { status: on ? 1 : 0 })
  await fetchList()
}

async function handleDelete(row: Nl2sqlModel) {
  await ElMessageBox.confirm(`确定删除模型「${row.modelName}」？`, '提示', { type: 'warning' })
  await nl2sqlApi.model.remove(row.id)
  ElMessage.success('已删除')
  await fetchList()
}

onMounted(fetchList)
</script>

<style scoped lang="scss">
@use '@/styles/page.scss';

.field-hint {
  font-size: 12px;
  color: var(--el-color-success);
  margin-top: 4px;
  line-height: 1.5;
}
.field-hint-warn {
  color: var(--el-color-warning);
}
.field-hint-inline {
  margin-left: 10px;
  font-size: 12px;
  color: var(--el-text-color-secondary);
}
.text-muted {
  color: var(--el-text-color-placeholder);
}
</style>
