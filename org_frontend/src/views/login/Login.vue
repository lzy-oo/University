<template>
  <div class="login-page">
    <aside class="login-brand">
      <div class="brand-inner">
        <div class="brand-logo">
          <SiteLogoMark size="lg" />
        </div>
        <h1>{{ siteStore.siteName }}</h1>
        <p class="brand-tagline">企业级组织、权限与配置一体化管理平台</p>
        <ul class="brand-features">
          <li><el-icon><CircleCheck /></el-icon>多层级部门与用户管理</li>
          <li><el-icon><CircleCheck /></el-icon>角色权限与菜单动态配置</li>
          <li><el-icon><CircleCheck /></el-icon>操作审计与系统参数中心</li>
        </ul>
      </div>
      <div class="brand-footer">{{ siteStore.footerText }} · 企业内部使用</div>
    </aside>
    <main class="login-panel">
      <div class="login-card">
        <div class="card-head">
          <h2>欢迎登录</h2>
          <p>请输入您的账号和密码</p>
        </div>
        <el-form :model="form" :rules="rules" ref="formRef" label-position="top" size="large">
          <el-form-item label="用户名" prop="username">
            <el-input
              v-model="form.username"
              placeholder="请输入用户名"
              :prefix-icon="User"
              clearable
            />
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="请输入密码"
              :prefix-icon="Lock"
              show-password
              @keyup.enter="handleLogin"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="loading" class="login-btn" @click="handleLogin">
              登 录
            </el-button>
          </el-form-item>
          <div class="extra-links">
            <router-link to="/forgot-password">忘记密码？</router-link>
            <router-link to="/register">注册账号</router-link>
          </div>
        </el-form>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, CircleCheck } from '@element-plus/icons-vue'
import SiteLogoMark from '@/components/SiteLogoMark.vue'
import { useAuthStore } from '@/store/auth'
import { useSiteStore } from '@/store/site'
import { usePermissionStore } from '@/store/permission'
import { getHomePath } from '@/utils/access'

const router = useRouter()
const authStore = useAuthStore()
const siteStore = useSiteStore()
const permissionStore = usePermissionStore()
const formRef = ref()
const loading = ref(false)

const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

/** 进入登录页时清空表单（避免演示默认值残留） */
onMounted(() => {
  form.username = ''
  form.password = ''
  formRef.value?.clearValidate()
})

async function handleLogin() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  try {
    await authStore.login(form)
    permissionStore.setRoles(authStore.userInfo?.roles || [])
    permissionStore.setPermissions(authStore.userInfo?.permissions || [])
    if (authStore.userInfo?.mustChangePassword) {
      ElMessage.warning('请先设置新密码')
      router.push('/force-change-password')
      return
    }
    await authStore.fetchUserInfo()
    await authStore.generateDynamicRoutes()
    ElMessage.success('登录成功')
    router.push(getHomePath())
  } catch {
    // error handled by interceptor
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
@use '@/styles/variables.scss' as *;

.login-page {
  display: flex;
  min-height: 100vh;
}

.login-brand {
  flex: 1;
  min-width: 0;
  background: linear-gradient(160deg, #001529 0%, #003a8c 55%, #1677ff 100%);
  color: #fff;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 48px 56px;
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    inset: 0;
    background: radial-gradient(circle at 20% 30%, rgba(255, 255, 255, 0.08) 0%, transparent 50%),
      radial-gradient(circle at 80% 70%, rgba(255, 255, 255, 0.05) 0%, transparent 40%);
    pointer-events: none;
  }

  .brand-inner {
    position: relative;
    z-index: 1;
    max-width: 420px;
  }

  .brand-logo {
    width: 64px;
    height: 64px;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.12);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 28px;
    backdrop-filter: blur(8px);
  }

  h1 {
    font-size: 28px;
    font-weight: 700;
    margin: 0 0 12px;
    letter-spacing: 0.02em;
  }

  .brand-tagline {
    font-size: 15px;
    color: rgba(255, 255, 255, 0.75);
    line-height: 1.6;
    margin: 0 0 36px;
  }

  .brand-features {
    list-style: none;
    padding: 0;
    margin: 0;

    li {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 14px;
      color: rgba(255, 255, 255, 0.85);
      margin-bottom: 14px;

      .el-icon {
        color: #95de64;
      }
    }
  }

  .brand-footer {
    position: relative;
    z-index: 1;
    font-size: 12px;
    color: rgba(255, 255, 255, 0.4);
  }
}

.login-panel {
  width: 480px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  background: linear-gradient(180deg, #fafbfc 0%, #fff 40%);
}

.login-card {
  width: 100%;
  max-width: 380px;
  padding: 36px 32px 32px;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 8px 32px rgba(22, 119, 255, 0.12), 0 2px 8px rgba(0, 0, 0, 0.06);
  border: 1px solid rgba(22, 119, 255, 0.08);

  .card-head {
    margin-bottom: 32px;

    h2 {
      margin: 0 0 8px;
      font-size: 24px;
      font-weight: 600;
      color: $text-primary;
    }

    p {
      margin: 0;
      font-size: 14px;
      color: $text-tertiary;
    }
  }

  .login-btn {
    width: 100%;
    height: 44px;
    font-size: 15px;
    font-weight: 500;
    border-radius: $radius-sm;
  }

  .extra-links {
    display: flex;
    align-items: center;
    justify-content: space-between;

    a {
      color: $primary-color;
      font-size: 14px;

      &:hover {
        color: $primary-hover;
      }
    }
  }
}

@media (max-width: 900px) {
  .login-brand {
    display: none;
  }
  .login-panel {
    width: 100%;
  }
}
</style>
