import { api } from './request'
import type { ApiResponse } from '@/types/api'

export interface AiMessage {
  role: 'user' | 'assistant' | 'system'
  content: string
}

export interface AiConfig {
  enabled: boolean
  model: string
  mode: 'llm' | 'local'
  tips: string
}

export interface AiChatResult {
  reply: string
  mode: 'llm' | 'local'
  model?: string
}

export const aiApi = {
  config(): Promise<ApiResponse<AiConfig>> {
    return api.get('/ai/config')
  },
  chat(messages: AiMessage[]): Promise<ApiResponse<AiChatResult>> {
    return api.post('/ai/chat', { messages })
  },
}
