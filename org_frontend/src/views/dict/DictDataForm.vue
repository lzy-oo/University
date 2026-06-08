<template>
  <el-dialog
    :model-value="visible"
    :title="isEdit ? '编辑字典数据' : '新增字典数据'"
    width="560px"
    destroy-on-close
    @update:model-value="$emit('update:visible', $event)"
    @closed="resetForm"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
      <el-form-item label="所属类型">
        <el-input :model-value="typeLabel" disabled />
      </el-form-item>
      <el-form-item label="字典标签" prop="dictLabel">
        <el-input v-model="form.dictLabel" placeholder="显示文本" />
      </el-form-item>
      <el-form-item label="字典键值" prop="dictValue">
        <el-input v-model="form.dictValue" placeholder="存储值" :disabled="isEdit" />
      </el-form-item>
      <el-form-item label="样式类名">
        <el-select v-model="form.cssClass" clearable placeholder="用于标签颜色" style="width: 100%;">
          <el-option v-for="c in CSS_CLASS_OPTIONS" :key="c.value" :label="c.label" :value="c.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="排序">
        <el-input-number v-model="form.sortOrder" :min="0" :max="9999" style="width: 100%;" />
      </el-form-item>
      <el-form-item label="默认项">
        <el-switch v-model="form.isDefault" />
      </el-form-item>
      <el-form-item label="状态">
        <el-radio-group v-model="form.status">
          <el-radio :value="1">启用</el-radio>
          <el-radio :value="0">禁用</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="备注">
        <el-input v-model="form.remark" type="textarea" :rows="2" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="$emit('update:visible', false)">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, watch, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { dictDataApi } from '@/api/dict'
import { CSS_CLASS_OPTIONS } from '@/types/dict'
import type { DictData, DictType } from '@/types/dict'

const props = defineProps<{
  visible: boolean
  formData: Partial<DictData>
  isEdit: boolean
  currentType: DictType | null
}>()
const emit = defineEmits<{ 'update:visible': [v: boolean]; saved: [] }>()

const formRef = ref()
const submitting = ref(false)
const form = reactive({
  dictTypeId: 0,
  dictLabel: '',
  dictValue: '',
  sortOrder: 0,
  status: 1,
  cssClass: '',
  isDefault: false,
  remark: '',
})

const typeLabel = computed(() =>
  props.currentType ? `${props.currentType.dictName}（${props.currentType.dictType}）` : '—',
)

const rules = {
  dictLabel: [{ required: true, message: '请输入字典标签', trigger: 'blur' }],
  dictValue: [{ required: true, message: '请输入字典键值', trigger: 'blur' }],
}

watch(() => props.visible, (val) => {
  if (!val || !props.currentType) return
  if (props.isEdit && props.formData) {
    Object.assign(form, {
      dictTypeId: props.formData.dictTypeId,
      dictLabel: props.formData.dictLabel || '',
      dictValue: props.formData.dictValue || '',
      sortOrder: props.formData.sortOrder ?? 0,
      status: props.formData.status ?? 1,
      cssClass: props.formData.cssClass || '',
      isDefault: props.formData.isDefault ?? false,
      remark: props.formData.remark || '',
    })
  } else {
    Object.assign(form, {
      dictTypeId: props.currentType.id,
      dictLabel: '',
      dictValue: '',
      sortOrder: 0,
      status: 1,
      cssClass: '',
      isDefault: false,
      remark: '',
    })
  }
})

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (props.isEdit) await dictDataApi.update(props.formData.id!, { ...form })
    else await dictDataApi.create({ ...form })
    ElMessage.success(props.isEdit ? '更新成功' : '新增成功')
    emit('update:visible', false)
    emit('saved')
  } finally {
    submitting.value = false
  }
}

function resetForm() {
  formRef.value?.clearValidate()
}
</script>
