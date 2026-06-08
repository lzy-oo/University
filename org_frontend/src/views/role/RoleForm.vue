<template>
  <el-dialog :model-value="visible" :title="isEdit ? '编辑角色' : '新增角色'" width="500px" @update:model-value="$emit('update:visible', $event)">
    <el-form :model="form" ref="formRef" label-width="100px" :rules="rules">
      <el-form-item label="角色名称" prop="roleName">
        <el-input v-model="form.roleName" placeholder="请输入角色名称" />
      </el-form-item>
      <el-form-item label="角色标识" prop="roleCode">
        <el-input v-model="form.roleCode" placeholder="请输入角色标识" :disabled="isEdit" />
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="form.description" type="textarea" placeholder="请输入描述" />
      </el-form-item>
      <el-form-item label="排序">
        <el-input-number v-model="form.sortOrder" :min="0" :max="9999" />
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
import { roleApi } from '@/api/role'
import type { Role } from '@/types/role'

const props = defineProps<{ visible: boolean; formData: Partial<Role>; isEdit: boolean }>()
const emit = defineEmits<{ 'update:visible': [v: boolean]; saved: [] }>()
const formRef = ref()
const submitting = ref(false)
const form = reactive({ roleName: '', roleCode: '', description: '', sortOrder: 0, status: 1 })
const rules = {
  roleName: [{ required: true, message: '请输入角色名称', trigger: 'blur' }],
  roleCode: [{ required: true, message: '请输入角色标识', trigger: 'blur' }],
}

watch(() => props.visible, (val) => {
  if (val && props.isEdit) {
    Object.assign(form, {
      roleName: props.formData.roleName || '',
      roleCode: props.formData.roleCode || '',
      description: props.formData.description || '',
      sortOrder: props.formData.sortOrder ?? 0,
      status: props.formData.status ?? 1,
    })
  } else if (val) {
    Object.assign(form, { roleName: '', roleCode: '', description: '', sortOrder: 0, status: 1 })
  }
})

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (props.isEdit) { await roleApi.update(props.formData.id!, form) }
    else { await roleApi.create(form) }
    ElMessage.success(props.isEdit ? '更新成功' : '新增成功')
    emit('update:visible', false)
    emit('saved')
  } finally { submitting.value = false }
}
</script>
