<template>
  <div class="page-container">
    <el-card shadow="never">
      <div class="page-header">
        <h3 class="page-title">数据源管理</h3>
        <p class="page-desc">配置业务库（db_analysis）或人力库（hr_dw）与表白名单；禁止将组织系统库 org_module 用于数据分析</p>
      </div>
      <div class="toolbar">
        <el-button type="primary" v-permission="'nl2sql:ds'" @click="openForm()">新增数据源</el-button>
        <el-button v-permission="'nl2sql:ds'" @click="applyPreset('biz')">业务库预设</el-button>
        <el-button v-permission="'nl2sql:ds'" @click="applyPreset('hr')">人力库预设</el-button>
        <el-button @click="fetchList">刷新</el-button>
      </div>
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column prop="dsName" label="名称" min-width="140" />
        <el-table-column prop="host" label="主机" width="120" />
        <el-table-column prop="port" label="端口" width="70" align="center" />
        <el-table-column prop="databaseName" label="库名" width="120" />
        <el-table-column label="表白名单" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">{{ (row.tableWhitelist || []).join(', ') || '—' }}</template>
        </el-table-column>
        <el-table-column label="连通" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.lastTestOk ? 'success' : 'info'" size="small">
              {{ row.lastTestOk ? '正常' : '未测' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openForm(row)">编辑</el-button>
            <el-button link @click="handleTest(row)">测试</el-button>
            <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="formVisible" :title="form.id ? '编辑数据源' : '新增数据源'" width="560px" destroy-on-close>
      <el-form :model="form" label-width="100px">
        <el-form-item label="名称" required>
          <el-input v-model="form.dsName" />
        </el-form-item>
        <el-form-item label="主机">
          <el-input v-model="form.host" />
        </el-form-item>
        <el-form-item label="端口">
          <el-input-number v-model="form.port" :min="1" :max="65535" />
        </el-form-item>
        <el-form-item label="库名" required>
          <el-input v-model="form.databaseName" />
        </el-form-item>
        <el-form-item label="用户名">
          <el-input v-model="form.username" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input
            v-model="form.password"
            type="password"
            show-password
            autocomplete="new-password"
            :placeholder="form.id ? '留空则不修改' : '只读账号 Nl2sqlRead@2026'"
          />
        </el-form-item>
        <el-form-item label="表白名单" required>
          <el-input
            v-model="whitelistText"
            type="textarea"
            :rows="3"
            placeholder="逗号分隔，如 employee,product,customer,sales_order"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveForm(false)">保存</el-button>
        <el-button type="success" :loading="saving" @click="saveForm(true)">保存并测试</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { nl2sqlApi } from '@/api/nl2sql'
import type { Nl2sqlDatasource, Nl2sqlDatasourceForm } from '@/types/nl2sql'

const list = ref<Nl2sqlDatasource[]>([])
const loading = ref(false)
const saving = ref(false)
const formVisible = ref(false)
const whitelistText = ref('')
const PRESETS = {
  biz: {
    dsName: '销售分析库',
    dbType: 'mysql',
    host: '127.0.0.1',
    port: 3306,
    databaseName: 'db_analysis',
    username: 'nl2sql_read',
    password: 'Nl2sqlRead@2026',
    tableWhitelist: ['employee', 'product', 'customer', 'sales_order'],
    status: 1,
  },
  hr: {
    dsName: '人力分析库',
    dbType: 'mysql',
    host: '127.0.0.1',
    port: 3306,
    databaseName: 'hr_dw',
    username: 'nl2sql_read',
    password: 'Nl2sqlRead@2026',
    tableWhitelist: ['department', 'employee', 'attendance', 'leave_request'],
    status: 1,
  },
} as const

const form = reactive<Nl2sqlDatasourceForm & { id?: number }>({
  dsName: '',
  dbType: 'mysql',
  host: '127.0.0.1',
  port: 3306,
  databaseName: '',
  username: 'nl2sql_read',
  password: '',
  tableWhitelist: [],
  status: 1,
})

async function fetchList() {
  loading.value = true
  try {
    const res = await nl2sqlApi.datasource.list({ page: 1, pageSize: 100 })
    list.value = res.data.records
  } finally {
    loading.value = false
  }
}

function applyPreset(key: keyof typeof PRESETS) {
  const preset = PRESETS[key]
  const existing = list.value.find((d) => d.databaseName === preset.databaseName)
  if (existing) {
    openForm(existing)
    ElMessage.info(`已打开已有数据源「${existing.dsName}」`)
    return
  }
  Object.assign(form, { id: undefined, ...preset })
  whitelistText.value = preset.tableWhitelist.join(',')
  formVisible.value = true
}

function openForm(row?: Nl2sqlDatasource) {
  if (row) {
    Object.assign(form, {
      id: row.id,
      dsName: row.dsName,
      dbType: row.dbType,
      host: row.host,
      port: row.port,
      databaseName: row.databaseName,
      username: row.username,
      password: '',
      tableWhitelist: row.tableWhitelist || [],
      status: row.status,
    })
    whitelistText.value = (row.tableWhitelist || []).join(',')
  } else {
    Object.assign(form, { id: undefined, ...PRESETS.biz, password: '' })
    whitelistText.value = PRESETS.biz.tableWhitelist.join(',')
  }
  formVisible.value = true
}

async function saveForm(andTest = false) {
  form.tableWhitelist = whitelistText.value.split(/[,，\s]+/).map((s) => s.trim()).filter(Boolean)
  if (!form.dsName || !form.databaseName || !form.tableWhitelist.length) {
    ElMessage.warning('请填写名称、库名和表白名单')
    return
  }
  if (!form.id && !form.password?.trim()) {
    ElMessage.warning('新增数据源请填写密码（只读账号默认 Nl2sqlRead@2026）')
    return
  }
  saving.value = true
  try {
    const payload: Record<string, unknown> = { ...form }
    delete payload.id
    const pwd = (form.password || '').trim()
    if (pwd) payload.password = pwd
    else delete payload.password
    let savedId = form.id
    if (form.id) await nl2sqlApi.datasource.update(form.id, payload)
    else {
      const res = await nl2sqlApi.datasource.create(payload as typeof form)
      savedId = res.data.id
    }
    await fetchList()
    if (andTest && savedId) {
      const testRes = await nl2sqlApi.datasource.test(savedId)
      if (testRes.data?.ok) {
        ElMessage.success('保存成功，连接正常')
        formVisible.value = false
      } else {
        ElMessage.error(testRes.message || '已保存，但连接测试失败，请检查账号密码')
      }
      await fetchList()
      return
    }
    ElMessage.success('保存成功')
    formVisible.value = false
  } finally {
    saving.value = false
  }
}

async function handleTest(row: Nl2sqlDatasource) {
  const res = await nl2sqlApi.datasource.test(row.id)
  ElMessage[res.data?.ok ? 'success' : 'error'](res.message)
  await fetchList()
}

async function handleDelete(row: Nl2sqlDatasource) {
  await ElMessageBox.confirm(`确定删除「${row.dsName}」？`, '提示', { type: 'warning' })
  await nl2sqlApi.datasource.remove(row.id)
  ElMessage.success('已删除')
  await fetchList()
}

onMounted(fetchList)
</script>

<style scoped lang="scss">
@use '@/styles/page.scss';
</style>
