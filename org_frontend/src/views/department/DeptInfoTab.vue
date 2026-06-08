<template>
  <div v-loading="loading" class="dept-info-tab">
    <el-descriptions v-if="dept" :column="2" border>
      <el-descriptions-item label="部门编码">{{ dept.deptCode || '—' }}</el-descriptions-item>
      <el-descriptions-item label="上级部门">{{ dept.parentName || '无' }}</el-descriptions-item>
      <el-descriptions-item label="负责人">
        <template v-if="dept.leaderName">
          {{ dept.leaderName }}
          <span v-if="dept.leaderUsername" class="text-muted">（{{ dept.leaderUsername }}）</span>
        </template>
        <span v-else class="text-muted">未设置</span>
      </el-descriptions-item>
      <el-descriptions-item label="联系电话">{{ dept.phone || '未设置' }}</el-descriptions-item>
      <el-descriptions-item label="邮箱">{{ dept.email || '未设置' }}</el-descriptions-item>
      <el-descriptions-item label="成员数">{{ dept.userCount ?? 0 }} 人</el-descriptions-item>
      <el-descriptions-item label="管理员数">{{ dept.adminCount ?? 0 }} 人</el-descriptions-item>
      <el-descriptions-item label="部门描述" :span="2">{{ dept.description || '暂无描述' }}</el-descriptions-item>
      <el-descriptions-item label="允许申请加入">
        <el-switch
          v-if="canEdit"
          :model-value="dept.allowJoin === 1"
          :loading="savingJoin"
          active-text="是"
          inactive-text="否"
          @change="(v: boolean) => handleAllowJoinChange(v)"
        />
        <el-tag v-else :type="dept.allowJoin ? 'success' : 'info'" size="small">
          {{ dept.allowJoin ? '是' : '否' }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="自动审批">
        <el-switch
          v-if="canEdit"
          :model-value="dept.autoApprove === 1"
          :loading="savingApprove"
          :disabled="!dept.allowJoin"
          active-text="是"
          inactive-text="否"
          @change="(v: boolean) => handleAutoApproveChange(v)"
        />
        <el-tag v-else :type="dept.autoApprove ? 'success' : 'info'" size="small">
          {{ dept.autoApprove ? '是' : '否' }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="排序">{{ dept.sortOrder }}</el-descriptions-item>
      <el-descriptions-item label="创建时间">{{ formatTime(dept.createTime) }}</el-descriptions-item>
    </el-descriptions>
    <el-empty v-else description="请选择部门" />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import dayjs from 'dayjs'
import { ElMessage } from 'element-plus'
import { departmentApi } from '@/api/department'
import type { Department } from '@/types/department'

const props = defineProps<{
  dept: Department | null
  loading?: boolean
  /** 拥有 dept:edit 时可切换「允许申请加入 / 自动审批」 */
  canEdit?: boolean
}>()

const emit = defineEmits<{ changed: [] }>()

const savingJoin = ref(false)
const savingApprove = ref(false)

function formatTime(t?: string | null) {
  return t ? dayjs(t).format('YYYY-MM-DD HH:mm:ss') : '—'
}

async function handleAllowJoinChange(enabled: boolean) {
  if (!props.dept?.id) return
  savingJoin.value = true
  try {
    const allowJoin = enabled ? 1 : 0
    const autoApprove = enabled ? (props.dept.autoApprove ?? 0) : 0
    await departmentApi.update(props.dept.id, { allowJoin, autoApprove })
    ElMessage.success(enabled ? '已开放申请加入' : '已关闭申请加入')
    emit('changed')
  } catch {
    /* 拦截器已提示 */
  } finally {
    savingJoin.value = false
  }
}

async function handleAutoApproveChange(enabled: boolean) {
  if (!props.dept?.id || !props.dept.allowJoin) return
  savingApprove.value = true
  try {
    await departmentApi.update(props.dept.id, { autoApprove: enabled ? 1 : 0 })
    ElMessage.success(enabled ? '已开启自动审批' : '已关闭自动审批')
    emit('changed')
  } catch {
    /* 拦截器已提示 */
  } finally {
    savingApprove.value = false
  }
}
</script>

<style scoped>
.text-muted {
  color: var(--el-text-color-secondary);
}
</style>
