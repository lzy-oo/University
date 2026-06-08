<template>
  <el-select
    :model-value="modelValue"
    :placeholder="placeholder"
    :disabled="disabled"
    :loading="loading"
    filterable
    clearable
    style="width: 100%"
    @update:model-value="$emit('update:modelValue', $event)"
    @change="$emit('change', $event)"
  >
    <el-option
      v-for="u in candidates"
      :key="u.id"
      :label="formatLabel(u)"
      :value="u.id"
    >
      <span>{{ u.displayName }}</span>
      <span class="dept-leader-option-meta">{{ u.username }} · {{ u.departmentName || '无部门' }}</span>
    </el-option>
  </el-select>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { departmentApi } from '@/api/department'
import type { DeptLeaderCandidate } from '@/types/department'

const props = withDefaults(
  defineProps<{
    modelValue?: number | null
    deptId?: number | null
    parentId?: number | null
    placeholder?: string
    disabled?: boolean
  }>(),
  {
    modelValue: null,
    deptId: null,
    parentId: null,
    placeholder: '请选择负责人（须为本部门或上级部门成员）',
    disabled: false,
  }
)

defineEmits<{
  'update:modelValue': [v: number | null]
  change: [v: number | null]
}>()

const loading = ref(false)
const candidates = ref<DeptLeaderCandidate[]>([])

function formatLabel(u: DeptLeaderCandidate) {
  return `${u.displayName}（${u.username}）`
}

async function loadCandidates() {
  if (!props.deptId && !props.parentId) {
    candidates.value = []
    return
  }
  loading.value = true
  try {
    const res = await departmentApi.leaderCandidates({
      deptId: props.deptId ?? undefined,
      parentId: props.parentId ?? undefined,
    })
    candidates.value = res.data
  } finally {
    loading.value = false
  }
}

watch(
  () => [props.deptId, props.parentId] as const,
  () => loadCandidates(),
  { immediate: true }
)
</script>

<style scoped>
.dept-leader-option-meta {
  margin-left: 8px;
  font-size: 12px;
  color: var(--el-text-color-secondary);
}
</style>
