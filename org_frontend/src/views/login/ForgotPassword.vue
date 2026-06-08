<template>
  <div class="forgot-page">
    <div class="forgot-card">
      <div class="card-head">
        <el-icon class="head-icon" :size="40"><WarningFilled /></el-icon>
        <h2>忘记密码</h2>
        <p>本系统暂不支持在线自助找回密码</p>
      </div>

      <el-alert type="info" :closable="false" show-icon class="hint-alert">
        <template #title>请联系系统管理员重置密码</template>
        <p>管理员可在「用户管理」中对您的账号执行「重置密码」，重置后请使用新密码登录；若系统要求首次改密，登录后按提示修改即可。</p>
      </el-alert>

      <ul class="steps">
        <li>向本单位或 IT 管理员说明需重置的<strong>用户名</strong>（必要时提供姓名、部门以便核对）。</li>
        <li>管理员重置后会告知您临时密码，请尽快登录并修改为自己的密码。</li>
        <li>请勿将密码告知他人或在公共渠道传递临时密码。</li>
      </ul>

      <el-button type="primary" class="back-btn" @click="$router.push('/login')">返回登录</el-button>
      <div class="extra-links">
        <router-link to="/register">注册账号</router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { WarningFilled } from '@element-plus/icons-vue'
</script>

<style scoped lang="scss">
@use '@/styles/variables.scss' as *;

.forgot-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: $bg-color;
  padding: 24px;
}

.forgot-card {
  width: 100%;
  max-width: 520px;
  padding: 40px 44px;
  background: $bg-elevated;
  border-radius: $radius-lg;
  border: 1px solid $border-color;
  box-shadow: $shadow-md;

  .card-head {
    margin-bottom: 24px;
    text-align: center;

    .head-icon {
      color: $primary-color;
      margin-bottom: 12px;
    }

    h2 {
      margin: 0 0 8px;
      font-size: 22px;
      font-weight: 600;
      color: $text-primary;
    }

    p {
      margin: 0;
      font-size: 14px;
      color: $text-tertiary;
    }
  }

  .hint-alert {
    margin-bottom: 20px;

    p {
      margin: 8px 0 0;
      font-size: 13px;
      line-height: 1.6;
      color: $text-secondary;
    }
  }

  .steps {
    margin: 0 0 28px;
    padding-left: 20px;
    font-size: 14px;
    line-height: 1.75;
    color: $text-secondary;

    li + li {
      margin-top: 10px;
    }
  }

  .back-btn {
    width: 100%;
    height: 44px;
  }

  .extra-links {
    margin-top: 16px;
    text-align: center;

    a {
      color: $primary-color;
      font-size: 14px;
    }
  }
}
</style>
