<template>
  <el-popover placement="bottom-end" :width="360" trigger="click" @show="loadList">
    <template #reference>
      <el-badge :value="unread" :hidden="unread === 0" :max="99" class="notify-badge">
        <el-button class="notify-btn" circle>
          <el-icon><Bell /></el-icon>
        </el-button>
      </el-badge>
    </template>
    <div class="notify-panel">
      <div class="notify-head">
        <span>消息通知</span>
        <el-button v-if="unread > 0" link type="primary" size="small" @click="markAllRead">
          全部已读
        </el-button>
      </div>
      <div v-loading="loading" class="notify-list">
        <div
          v-for="item in records"
          :key="item.id"
          class="notify-item"
          :class="{ unread: !item.isRead }"
          @click="markOne(item)"
        >
          <div class="notify-title">{{ item.title }}</div>
          <div class="notify-content">{{ item.content }}</div>
          <div class="notify-time">{{ formatTime(item.createTime) }}</div>
        </div>
        <el-empty v-if="!loading && !records.length" description="暂无消息" :image-size="64" />
      </div>
    </div>
  </el-popover>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Bell } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import { notificationApi, type NotificationItem } from '@/api/notification'

const unread = ref(0)
const records = ref<NotificationItem[]>([])
const loading = ref(false)

function formatTime(t: string) {
  return t ? dayjs(t).format('MM-DD HH:mm') : ''
}

async function refreshUnread() {
  try {
    const res = await notificationApi.unreadCount()
    unread.value = res.data.count
  } catch {
    unread.value = 0
  }
}

async function loadList() {
  loading.value = true
  try {
    const res = await notificationApi.list()
    records.value = res.data.records
    unread.value = res.data.unread
  } finally {
    loading.value = false
  }
}

async function markOne(item: NotificationItem) {
  if (item.isRead) return
  await notificationApi.markRead(item.id)
  item.isRead = true
  unread.value = Math.max(0, unread.value - 1)
}

async function markAllRead() {
  await notificationApi.readAll()
  records.value.forEach((r) => { r.isRead = true })
  unread.value = 0
}

onMounted(refreshUnread)

defineExpose({ refreshUnread })
</script>

<style scoped lang="scss">
.notify-badge {
  :deep(.el-badge__content) {
    border: none;
  }
}
.notify-btn {
  border: 1px solid #e8e8e8;
  background: #fff;
  width: 36px;
  height: 36px;
  &:hover {
    color: var(--el-color-primary);
    border-color: var(--el-color-primary);
  }
}
.notify-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-weight: 600;
  margin-bottom: 10px;
  padding-bottom: 8px;
  border-bottom: 1px solid #f0f0f0;
}
.notify-list {
  max-height: 320px;
  overflow-y: auto;
}
.notify-item {
  padding: 10px 8px;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s;
  &.unread {
    background: #f0f7ff;
  }
  &:hover {
    background: #f5f7fa;
  }
}
.notify-title {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}
.notify-content {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.notify-time {
  font-size: 11px;
  color: #c0c4cc;
  margin-top: 6px;
}
</style>
