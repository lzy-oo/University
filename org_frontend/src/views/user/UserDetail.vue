<template>
  <el-card v-loading="loading">
    <template #header><span>用户详情</span></template>
    <el-descriptions v-if="user" :column="2" border>
      <el-descriptions-item label="ID">{{ user.id }}</el-descriptions-item>
      <el-descriptions-item label="用户名">{{ user.username }}</el-descriptions-item>
      <el-descriptions-item label="昵称">{{ user.nickname }}</el-descriptions-item>
      <el-descriptions-item label="真实姓名">{{ user.realName }}</el-descriptions-item>
      <el-descriptions-item label="邮箱">{{ user.email }}</el-descriptions-item>
      <el-descriptions-item label="手机号">{{ user.telephone }}</el-descriptions-item>
      <el-descriptions-item label="状态">{{ user.status === 1 ? '启用' : '禁用' }}</el-descriptions-item>
      <el-descriptions-item label="创建时间">{{ user.createTime }}</el-descriptions-item>
    </el-descriptions>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { userApi } from '@/api/user'
import type { User } from '@/types/user'

const route = useRoute()
const user = ref<User | null>(null)
const loading = ref(false)

onMounted(async () => {
  loading.value = true
  const res = await userApi.detail(Number(route.params.id))
  user.value = res.data
  loading.value = false
})
</script>
