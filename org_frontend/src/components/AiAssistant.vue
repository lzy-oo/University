<template>
  <div class="ai-assistant">
    <transition name="fab-pop">
      <el-button
        v-show="!assistantStore.visible"
        class="ai-fab"
        type="primary"
        circle
        size="large"
        @click="assistantStore.open"
      >
        <el-icon :size="22"><ChatDotRound /></el-icon>
      </el-button>
    </transition>

    <el-drawer
      v-model="assistantStore.visible"
      title="AI 小助手"
      direction="rtl"
      size="400px"
      :append-to-body="true"
      class="ai-drawer"
    >
      <template #header>
        <div class="drawer-head">
          <div class="drawer-title">
            <el-icon class="title-icon"><MagicStick /></el-icon>
            AI 小助手
          </div>
          <el-tag size="small" :type="aiConfig?.enabled ? 'success' : 'info'" effect="plain">
            {{ aiConfig?.enabled ? '大模型' : '内置指引' }}
          </el-tag>
        </div>
      </template>

      <div class="ai-body">
        <div class="tips-bar" v-if="aiConfig?.tips">
          <el-icon><InfoFilled /></el-icon>
          <span>{{ aiConfig.tips }}</span>
        </div>

        <div ref="msgListRef" class="msg-list">
          <div
            v-for="(msg, idx) in messages"
            :key="idx"
            class="msg-row"
            :class="msg.role"
          >
            <div class="avatar">
              <el-icon v-if="msg.role === 'assistant'"><MagicStick /></el-icon>
              <el-icon v-else><User /></el-icon>
            </div>
            <div class="bubble">
              <div class="bubble-text" v-html="formatContent(msg.content)" />
            </div>
          </div>
          <div v-if="loading" class="msg-row assistant">
            <div class="avatar"><el-icon><MagicStick /></el-icon></div>
            <div class="bubble typing">
              <span class="dot" /><span class="dot" /><span class="dot" />
            </div>
          </div>
        </div>

        <div class="quick-chips">
          <el-tag
            v-for="q in quickQuestions"
            :key="q"
            class="chip"
            effect="plain"
            @click="sendQuick(q)"
          >
            {{ q }}
          </el-tag>
        </div>

        <div class="input-bar">
          <el-input
            v-model="inputText"
            type="textarea"
            :rows="2"
            placeholder="输入问题，Enter 发送，Shift+Enter 换行"
            resize="none"
            @keydown.enter.exact.prevent="handleSend"
          />
          <el-button type="primary" :loading="loading" :disabled="!inputText.trim()" @click="handleSend">
            发送
          </el-button>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, onMounted } from 'vue'
import { ChatDotRound, MagicStick, User, InfoFilled } from '@element-plus/icons-vue'
import { useAssistantStore } from '@/store/assistant'
import { useAuthStore } from '@/store/auth'
import { aiApi, type AiMessage, type AiConfig } from '@/api/ai'
import { escapeHtml } from '@/utils/escapeHtml'

const assistantStore = useAssistantStore()
const authStore = useAuthStore()

const messages = ref<AiMessage[]>([])
const inputText = ref('')
const loading = ref(false)
const aiConfig = ref<AiConfig | null>(null)
const msgListRef = ref<HTMLElement>()

const quickQuestions = [
  '系统概况',
  '如何使用用户管理？',
  '部门树怎么维护？',
  '字典管理是什么？',
]

function formatContent(text: string) {
  const safe = escapeHtml(text || '')
  return safe
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>')
}

function scrollBottom() {
  nextTick(() => {
    const el = msgListRef.value
    if (el) el.scrollTop = el.scrollHeight
  })
}

function initWelcome() {
  const name = authStore.userInfo?.nickname || authStore.userInfo?.username || '管理员'
  messages.value = [{
    role: 'assistant',
    content: `你好，${name}！我是组织架构管理系统的 AI 小助手，可以解答系统使用问题、查看简要统计。试试下方快捷问题吧。`,
  }]
}

async function loadConfig() {
  try {
    const res = await aiApi.config()
    aiConfig.value = res.data
  } catch {
    aiConfig.value = { enabled: false, model: '', mode: 'local', tips: '内置指引模式' }
  }
}

async function handleSend() {
  const text = inputText.value.trim()
  if (!text || loading.value) return
  inputText.value = ''
  messages.value.push({ role: 'user', content: text })
  scrollBottom()
  loading.value = true
  try {
    const res = await aiApi.chat(messages.value.filter((m) => m.role !== 'system'))
    messages.value.push({ role: 'assistant', content: res.data.reply })
  } catch {
    messages.value.push({
      role: 'assistant',
      content: '请求失败，请确认后端已启动并已登录。也可稍后重试。',
    })
  } finally {
    loading.value = false
    scrollBottom()
  }
}

function sendQuick(q: string) {
  inputText.value = q
  handleSend()
}

onMounted(() => {
  initWelcome()
  loadConfig()
})
</script>

<style scoped lang="scss">
.ai-fab {
  position: fixed;
  right: 24px;
  bottom: 28px;
  z-index: 2000;
  width: 52px;
  height: 52px;
  box-shadow: 0 4px 16px rgba(22, 119, 255, 0.35);
}

.fab-pop-enter-active,
.fab-pop-leave-active {
  transition: transform 0.2s, opacity 0.2s;
}
.fab-pop-enter-from,
.fab-pop-leave-to {
  transform: scale(0.6);
  opacity: 0;
}

.drawer-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  padding-right: 8px;
}

.drawer-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 16px;
  .title-icon {
    color: #1677ff;
  }
}

.ai-body {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 120px);
  margin: -12px -20px -20px;
  padding: 0 16px 16px;
}

.tips-bar {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  font-size: 12px;
  color: #909399;
  background: #f4f4f5;
  border-radius: 8px;
  padding: 8px 10px;
  margin-bottom: 12px;
  line-height: 1.5;
}

.msg-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px 4px;
  min-height: 200px;
}

.msg-row {
  display: flex;
  gap: 10px;
  margin-bottom: 14px;
  &.user {
    flex-direction: row-reverse;
    .bubble {
      background: #1677ff;
      color: #fff;
      border-radius: 12px 12px 4px 12px;
    }
    .avatar {
      background: #ecf5ff;
      color: #1677ff;
    }
  }
  &.assistant {
    .bubble {
      background: #f5f7fa;
      color: #303133;
      border-radius: 12px 12px 12px 4px;
    }
    .avatar {
      background: linear-gradient(135deg, #626aef, #409eff);
      color: #fff;
    }
  }
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.bubble {
  max-width: 85%;
  padding: 10px 12px;
  font-size: 13px;
  line-height: 1.6;
  word-break: break-word;
}

.bubble-text :deep(strong) {
  font-weight: 600;
}

.typing {
  display: flex;
  gap: 4px;
  align-items: center;
  padding: 14px 16px;
  .dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #909399;
    animation: blink 1.2s infinite;
    &:nth-child(2) { animation-delay: 0.2s; }
    &:nth-child(3) { animation-delay: 0.4s; }
  }
}

@keyframes blink {
  0%, 80%, 100% { opacity: 0.3; }
  40% { opacity: 1; }
}

.quick-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 8px 0 12px;
  .chip {
    cursor: pointer;
    &:hover {
      border-color: #409eff;
      color: #1677ff;
    }
  }
}

.input-bar {
  display: flex;
  flex-direction: column;
  gap: 8px;
  border-top: 1px solid #ebeef5;
  padding-top: 12px;
}
</style>
