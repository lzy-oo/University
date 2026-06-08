<template>
  <div class="page-container dict-manage">
    <el-card shadow="never" class="header-card">
      <div class="page-header">
        <h3 class="page-title">字典管理</h3>
        <p class="page-desc">维护字典类型与字典数据，供下拉选项、状态标签等业务场景统一引用</p>
      </div>
      <el-row :gutter="12" class="stat-row">
        <el-col :xs="12" :sm="6">
          <MiniStat label="字典类型" :value="stats.typeTotal" icon="doc" />
        </el-col>
        <el-col :xs="12" :sm="6">
          <MiniStat label="启用类型" :value="stats.typeEnabled" tone="ok" icon="check" />
        </el-col>
        <el-col :xs="12" :sm="6">
          <MiniStat label="字典数据" :value="stats.dataTotal" icon="setting" />
        </el-col>
        <el-col :xs="12" :sm="6">
          <MiniStat label="启用数据" :value="stats.dataEnabled" tone="ok" icon="check" />
        </el-col>
      </el-row>
    </el-card>

    <PageSkeleton v-if="typeLoading && isFirstLoad" :stats="4" type="table" />
    <el-row v-else :gutter="16" class="main-row">
      <!-- 字典类型 -->
      <el-col :xs="24" :lg="9">
        <el-card shadow="never" class="panel-card">
          <div class="panel-head">
            <span class="panel-title">字典类型</span>
            <el-button type="primary" size="small" v-permission="'dict:add'" @click="handleAddType">
              新增类型
            </el-button>
          </div>
          <el-input
            v-model="typeKeyword"
            placeholder="搜索类型名称 / 编码"
            clearable
            size="small"
            class="panel-filter"
            @keyup.enter="loadTypes"
          />
          <el-table
            :data="typeList"
            v-loading="typeLoading && !isFirstLoad"
            highlight-current-row
            size="small"
            max-height="480"
            @current-change="onTypeSelect"
          >
            <el-table-column prop="dictName" label="名称" min-width="100" show-overflow-tooltip />
            <el-table-column prop="dictType" label="编码" min-width="120" show-overflow-tooltip>
              <template #default="{ row }">
                <code class="type-code">{{ row.dictType }}</code>
              </template>
            </el-table-column>
            <el-table-column prop="dataCount" label="数据" width="52" align="center" />
            <el-table-column prop="status" label="状态" width="64" align="center">
              <template #default="{ row }">
                <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
                  {{ row.status === 1 ? '启用' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100" fixed="right">
              <template #default="{ row }">
                <el-button link type="primary" size="small" @click.stop="handleEditType(row)" v-permission="'dict:edit'">
                  编辑
                </el-button>
                <el-popconfirm title="删除类型将同时删除其下所有字典数据" @confirm="handleDeleteType(row.id)">
                  <template #reference>
                    <el-button link type="danger" size="small" @click.stop v-permission="'dict:delete'">删除</el-button>
                  </template>
                </el-popconfirm>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <!-- 字典数据 -->
      <el-col :xs="24" :lg="15">
        <el-card shadow="never" class="panel-card">
          <div class="panel-head">
            <span class="panel-title">
              字典数据
              <template v-if="currentType">
                — {{ currentType.dictName }}
                <el-tag size="small" type="info" effect="plain" style="margin-left: 8px;">{{ currentType.dictType }}</el-tag>
              </template>
            </span>
            <el-button
              type="primary"
              size="small"
              :disabled="!currentType"
              v-permission="'dict:add'"
              @click="handleAddData"
            >
              新增数据
            </el-button>
          </div>
          <template v-if="currentType">
            <div class="panel-toolbar">
              <el-input
                v-model="dataKeyword"
                placeholder="搜索标签 / 键值"
                clearable
                size="small"
                style="width: 200px;"
                @keyup.enter="loadData"
              />
              <el-button size="small" type="primary" @click="loadData">查询</el-button>
              <el-button
                size="small"
                :disabled="!selectedDataIds.length"
                v-permission="'dict:delete'"
                @click="handleBatchDeleteData"
              >
                批量删除
              </el-button>
            </div>
            <el-table
              :data="dataList"
              v-loading="dataLoading && !isFirstLoad"
              size="small"
              stripe
              class="data-table"
              @selection-change="(rows: DictData[]) => (selectedDataIds = rows.map((r) => r.id))"
            >
              <el-table-column type="selection" width="42" />
              <el-table-column type="index" label="序号" width="56" align="center" />
              <el-table-column prop="dictLabel" label="字典标签" min-width="100" />
              <el-table-column prop="dictValue" label="字典键值" min-width="90">
                <template #default="{ row }">
                  <code class="value-code">{{ row.dictValue }}</code>
                </template>
              </el-table-column>
              <el-table-column prop="cssClass" label="样式" width="88" align="center">
                <template #default="{ row }">
                  <el-tag v-if="row.cssClass" :type="tagType(row.cssClass)" size="small">{{ row.cssClass }}</el-tag>
                  <span v-else class="text-muted">—</span>
                </template>
              </el-table-column>
              <el-table-column prop="sortOrder" label="排序" width="60" align="center" />
              <el-table-column prop="isDefault" label="默认" width="60" align="center">
                <template #default="{ row }">
                  <el-icon v-if="row.isDefault" color="#67c23a"><Select /></el-icon>
                  <span v-else>—</span>
                </template>
              </el-table-column>
              <el-table-column prop="status" label="状态" width="72" align="center">
                <template #default="{ row }">
                  <el-switch
                    :model-value="row.status === 1"
                    size="small"
                    @change="handleDataStatus(row)"
                    v-permission="'dict:edit'"
                  />
                </template>
              </el-table-column>
              <el-table-column label="操作" width="120" fixed="right">
                <template #default="{ row }">
                  <el-button link type="primary" size="small" @click="handleEditData(row)" v-permission="'dict:edit'">编辑</el-button>
                  <el-popconfirm title="确定删除？" @confirm="handleDeleteData(row.id)">
                    <template #reference>
                      <el-button link type="danger" size="small" v-permission="'dict:delete'">删除</el-button>
                    </template>
                  </el-popconfirm>
                </template>
              </el-table-column>
            </el-table>
            <el-pagination
              v-model:current-page="dataPage"
              v-model:page-size="dataPageSize"
              :total="dataTotal"
              :page-sizes="[10, 20, 50]"
              layout="total, sizes, prev, pager, next"
              small
              class="pagination"
              @change="loadData"
            />
          </template>
          <el-empty v-else description="请先在左侧选择字典类型" :image-size="80" />
        </el-card>
      </el-col>
    </el-row>

    <DictTypeForm
      v-model:visible="typeFormVisible"
      :form-data="currentTypeForm"
      :is-edit="typeIsEdit"
      @saved="onTypeSaved"
    />
    <DictDataForm
      v-model:visible="dataFormVisible"
      :form-data="currentDataForm"
      :is-edit="dataIsEdit"
      :current-type="currentType"
      @saved="onDataSaved"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Select } from '@element-plus/icons-vue'
import { dictTypeApi, dictDataApi } from '@/api/dict'
import DictTypeForm from './DictTypeForm.vue'
import MiniStat from '@/components/MiniStat.vue'
import PageSkeleton from '@/components/PageSkeleton.vue'
import { useFirstLoad } from '@/composables/useFirstLoad'
import DictDataForm from './DictDataForm.vue'
import type { DictType, DictData, DictStats } from '@/types/dict'

const stats = reactive<DictStats>({
  typeTotal: 0,
  typeEnabled: 0,
  dataTotal: 0,
  dataEnabled: 0,
})

const { isFirstLoad, markLoaded } = useFirstLoad()
const typeLoading = ref(false)
const typeList = ref<DictType[]>([])
const typeKeyword = ref('')
const currentType = ref<DictType | null>(null)
const typeFormVisible = ref(false)
const typeIsEdit = ref(false)
const currentTypeForm = ref<Partial<DictType>>({})

const dataLoading = ref(false)
const dataList = ref<DictData[]>([])
const dataTotal = ref(0)
const dataPage = ref(1)
const dataPageSize = ref(10)
const dataKeyword = ref('')
const selectedDataIds = ref<number[]>([])
const dataFormVisible = ref(false)
const dataIsEdit = ref(false)
const currentDataForm = ref<Partial<DictData>>({})

function tagType(css: string) {
  const allowed = ['primary', 'success', 'warning', 'danger', 'info'] as const
  return allowed.includes(css as typeof allowed[number]) ? css : 'info'
}

async function loadStats() {
  const res = await dictTypeApi.stats()
  Object.assign(stats, res.data)
}

async function loadTypes() {
  typeLoading.value = true
  try {
    const res = await dictTypeApi.list({
      page: 1,
      pageSize: 200,
      search: typeKeyword.value || undefined,
    })
    typeList.value = res.data.records
    if (currentType.value) {
      const found = typeList.value.find((t) => t.id === currentType.value!.id)
      currentType.value = found || typeList.value[0] || null
    } else if (typeList.value.length) {
      currentType.value = typeList.value[0]
    }
    if (currentType.value) loadData()
  } finally {
    typeLoading.value = false
    markLoaded()
  }
}

async function loadData() {
  if (!currentType.value) return
  dataLoading.value = true
  try {
    const res = await dictDataApi.list({
      page: dataPage.value,
      pageSize: dataPageSize.value,
      dictType: currentType.value.id,
      search: dataKeyword.value || undefined,
    })
    dataList.value = res.data.records
    dataTotal.value = res.data.total
  } finally {
    dataLoading.value = false
  }
}

function onTypeSelect(row: DictType | null) {
  if (!row) return
  currentType.value = row
  dataPage.value = 1
  loadData()
}

function handleAddType() {
  typeIsEdit.value = false
  currentTypeForm.value = {}
  typeFormVisible.value = true
}

function handleEditType(row: DictType) {
  typeIsEdit.value = true
  currentTypeForm.value = { ...row }
  typeFormVisible.value = true
}

async function handleDeleteType(id: number) {
  await dictTypeApi.remove(id)
  ElMessage.success('删除成功')
  if (currentType.value?.id === id) currentType.value = null
  onTypeSaved()
}

function handleAddData() {
  dataIsEdit.value = false
  currentDataForm.value = {}
  dataFormVisible.value = true
}

function handleEditData(row: DictData) {
  dataIsEdit.value = true
  currentDataForm.value = { ...row }
  dataFormVisible.value = true
}

async function handleDeleteData(id: number) {
  await dictDataApi.remove(id)
  ElMessage.success('删除成功')
  onDataSaved()
}

async function handleBatchDeleteData() {
  await ElMessageBox.confirm(`确定删除选中的 ${selectedDataIds.value.length} 条数据？`, '批量删除', { type: 'warning' })
  await dictDataApi.batchDelete(selectedDataIds.value)
  ElMessage.success('批量删除成功')
  onDataSaved()
}

async function handleDataStatus(row: DictData) {
  await dictDataApi.update(row.id, { status: row.status === 1 ? 0 : 1 })
  ElMessage.success('状态已更新')
  loadData()
  loadStats()
}

function onTypeSaved() {
  loadTypes()
  loadStats()
}

function onDataSaved() {
  loadData()
  loadTypes()
  loadStats()
}

onMounted(async () => {
  await loadStats()
  await loadTypes()
})
</script>

<style scoped lang="scss">
@import '@/styles/page.scss';

.header-card {
  margin-bottom: 16px;
}

.stat-row .mini-stat {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 12px 14px;
  margin-bottom: 8px;
  .mini-label {
    display: block;
    font-size: 12px;
    color: #909399;
  }
  .mini-value {
    font-size: 22px;
    font-weight: 700;
    color: #303133;
    margin-top: 4px;
  }
  &.ok .mini-value { color: #67c23a; }
}

.panel-card {
  min-height: 560px;
}

.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.panel-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}

.panel-filter {
  margin-bottom: 12px;
}

.panel-toolbar {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.type-code,
.value-code {
  font-size: 12px;
  color: #606266;
  background: #f5f7fa;
  padding: 2px 6px;
  border-radius: 4px;
}

.text-muted {
  color: #c0c4cc;
}

.pagination {
  margin-top: 12px;
  justify-content: flex-end;
}

.main-row {
  margin-top: 0;
}
</style>
