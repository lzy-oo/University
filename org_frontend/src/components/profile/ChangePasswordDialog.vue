<template>
  <el-dialog
    :model-value="visible"
    title="修改登录密码"
    width="440px"
    destroy-on-close
    @update:model-value="$emit('update:visible', $event)"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
      <el-form-item label="原密码" prop="oldPassword">
        <el-input v-model="form.oldPassword" type="password" show-password placeholder="请输入原密码" />
      </el-form-item>
      <el-form-item label="新密码" prop="newPassword">
        <el-input v-model="form.newPassword" type="password" show-password placeholder="至少6位，含字母和数字" />
      </el-form-item>
      <el-form-item label="确认密码" prop="confirmPassword">
        <el-input v-model="form.confirmPassword" type="password" show-password placeholder="请再次输入新密码" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="$emit('update:visible', false)">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { userApi } from '@/api/user'
import { validatePassword } from '@/utils/validate'

defineProps<{ visible: boolean }>()
const emit = defineEmits<{ 'update:visible': [v: boolean] }>()

const formRef = ref()
const submitting = ref(false)
const form = reactive({ oldPassword: '', newPassword: '', confirmPassword: '' })

const rules = {
  oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  newPassword: [{
    validator: (_: unknown, val: string, cb: (e?: Error) => void) => {
      const r = validatePassword(val)
      if (!r.valid) cb(new Error(r.message))
      else cb()
    },
    trigger: 'blur',
  }],
  confirmPassword: [{
    validator: (_: unknown, val: string, cb: (e?: Error) => void) => {
      if (val !== form.newPassword) cb(new Error('两次输入的密码不一致'))
      else cb()
    },
    trigger: 'blur',
  }],
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    await userApi.updatePassword({
      oldPassword: form.oldPassword,
      newPassword: form.newPassword,
    })
    ElMessage.success('密码修改成功，请重新登录')
    emit('update:visible', false)
    Object.assign(form, { oldPassword: '', newPassword: '', confirmPassword: '' })
  } finally {
    submitting.value = false
  }
}
</script>
