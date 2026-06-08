export interface SysConfig {
  id: number
  configKey: string
  configValue: string
  configType: number
  description: string
  sortOrder: number
  status: number
  createTime: string
}

export interface ConfigForm {
  configKey: string
  configValue: string
  configType: number
  description: string
  sortOrder?: number
  status: number
}

export interface ConfigStats {
  total: number
  enabled: number
  disabled: number
  byType: Record<string, number>
}

export const CONFIG_TYPE_OPTIONS = [
  { value: 0, label: '字符串', tag: 'info' as const },
  { value: 1, label: '数字', tag: 'warning' as const },
  { value: 2, label: '布尔', tag: 'success' as const },
  { value: 3, label: 'JSON', tag: 'danger' as const },
]

export const CONFIG_KEY_PRESETS = [
  { key: 'site_name', label: '系统名称', type: 0, desc: '显示在登录页与浏览器标题' },
  { key: 'site_logo', label: '系统 Logo', type: 0, desc: 'Logo 图片 URL' },
  { key: 'footer_text', label: '页脚文案', type: 0, desc: '页面底部版权信息' },
  {
    key: 'default_password',
    label: '导入默认密码模板',
    type: 0,
    desc: '手工新增/导入密码留空时按模板生成，如 {username}@Org26；启用后强制首次登录改密',
  },
  { key: 'session_timeout', label: '会话超时', type: 1, desc: '分钟' },
  { key: 'enable_register', label: '开放注册', type: 2, desc: '是否允许自助注册' },
  { key: 'system_notice', label: '系统公告', type: 3, desc: 'JSON 格式公告配置' },
]
