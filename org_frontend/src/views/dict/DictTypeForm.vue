<template>
  <el-dialog
    :model-value="visible"
    :title="isEdit ? '编辑字典类型' : '新增字典类型'"
    width="520px"
    destroy-on-close
    @update:model-value="$emit('update:visible', $event)"
    @closed="resetForm"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="110px">
      <el-form-item label="字典名称" prop="dictName">
        <el-input v-model="form.dictName" placeholder="如：用户性别" />
      </el-form-item>
      <el-form-item label="类型编码" prop="dictType">
        <el-input v-model="form.dictType" placeholder="如：sys_user_gender" :disabled="isEdit" />
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="form.description" type="textarea" :rows="2" />
      </el-form-item>
      <el-form-item label="状态">
        <el-radio-group v-model="form.status">
          <el-radio :value="1">启用</el-radio>
          <el-radio :value="0">禁用</el-radio>
        </el-radio-group>
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="$emit('update:visible', false)">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { dictTypeApi } from '@/api/dict'
import type { DictType } from '@/types/dict'

const props = defineProps<{ visible: boolean; formData: Partial<DictType>; isEdit: boolean }>()
const emit = defineEmits<{ 'update:visible': [v: boolean]; saved: [] }>()

const formRef = ref()
const submitting = ref(false)
const form = reactive({ dictName: '', dictType: '', description: '', status: 1 })

const rules = {
  dictName: [{ required: true, message: '请输入字典名称', trigger: 'blur' }],
  dictType: [
    { required: true, message: '请输入类型编码', trigger: 'blur' },
    { pattern: /^[a-z][a-z0-9_]*$/, message: '小写字母开头，仅含字母数字下划线', trigger: 'blur' },
  ],
}

watch(() => props.visible, (val) => {
  if (!val) return
  if (props.isEdit && props.formData) {
    Object.assign(form, {
      dictName: props.formData.dictName || '',
      dictType: props.formData.dictType || '',
      description: props.formData.description || '',
      status: props.formData.status ?? 1,
    })
  } else {
    Object.assign(form, { dictName: '', dictType: '', description: '', status: 1 })
  }
})

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (props.isEdit) await dictTypeApi.update(props.formData.id!, { ...form })
    else await dictTypeApi.create({ ...form })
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
