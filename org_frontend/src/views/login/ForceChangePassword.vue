<template>
  <div class="force-page">
    <div class="force-card">
      <h1>设置新密码</h1>
      <p class="hint">管理员已通过批量导入为您开通账号，请设置个人登录密码后再使用系统。</p>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px" @submit.prevent>
        <el-form-item label="新密码" prop="newPassword">
          <el-input
            v-model="form.newPassword"
            type="password"
            show-password
            placeholder="至少6位，含字母和数字"
          />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input
            v-model="form.confirmPassword"
            type="password"
            show-password
            placeholder="请再次输入新密码"
          />
        </el-form-item>
        <el-button type="primary" :loading="loading" class="submit-btn" @click="handleSubmit">
          确认并进入系统
        </el-button>
      </el-form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { userApi } from '@/api/user'
import { useAuthStore } from '@/store/auth'
import { validatePassword } from '@/utils/validate'
import { getHomePath } from '@/utils/access'

const router = useRouter()
const authStore = useAuthStore()
const formRef = ref()
const loading = ref(false)
const form = reactive({ newPassword: '', confirmPassword: '' })

const rules = {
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
  loading.value = true
  try {
    await userApi.forceChangePassword({ newPassword: form.newPassword })
    await authStore.fetchUserInfo()
    await authStore.generateDynamicRoutes()
    ElMessage.success('密码已更新')
    router.replace(getHomePath())
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
.force-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #1e3a5f 0%, #0f172a 100%);
  padding: 24px;
}
.force-card {
  width: 100%;
  max-width: 440px;
  background: #fff;
  border-radius: 12px;
  padding: 32px 28px;
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.2);
  h1 {
    margin: 0 0 8px;
    font-size: 22px;
    color: #1e293b;
  }
  .hint {
    margin: 0 0 24px;
    font-size: 13px;
    color: #64748b;
    line-height: 1.5;
  }
  .submit-btn {
    width: 100%;
    margin-top: 8px;
  }
}
</style>
