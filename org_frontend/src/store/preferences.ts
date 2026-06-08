import { defineStore } from 'pinia'
import { ref, watch } from 'vue'

export type FontSizeKey = 'default' | 'large' | 'xlarge'
export type ThemeKey = 'blue' | 'green' | 'orange' | 'purple'
export type ColorMode = 'light' | 'dark'

const FONT_MAP: Record<FontSizeKey, string> = {
  default: '14px',
  large: '16px',
  xlarge: '18px',
}

const THEME_MAP: Record<ThemeKey, string> = {
  blue: '#409eff',
  green: '#67c23a',
  orange: '#e6a23c',
  purple: '#626aef',
}

function load<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key)
    return raw ? JSON.parse(raw) : fallback
  } catch {
    return fallback
  }
}

export const usePreferencesStore = defineStore('preferences', () => {
  const fontSize = ref<FontSizeKey>(load('pref_font_size', 'large'))
  const themeColor = ref<ThemeKey>(load('pref_theme', 'blue'))
  const colorMode = ref<ColorMode>(load('pref_color_mode', 'light'))
  const messageNotify = ref(load('pref_msg_notify', true))
  const emailDigest = ref(load('pref_email_digest', false))

  function applyToDocument() {
    const root = document.documentElement
    root.style.setProperty('--app-font-size', FONT_MAP[fontSize.value])
    root.style.setProperty('--el-font-size-base', FONT_MAP[fontSize.value])
    root.style.setProperty('--app-primary', THEME_MAP[themeColor.value])
    root.style.setProperty('--el-color-primary', THEME_MAP[themeColor.value])
    root.setAttribute('data-color-mode', colorMode.value)
    root.classList.toggle('dark', colorMode.value === 'dark')
  }

  function savePrefs() {
    localStorage.setItem('pref_font_size', JSON.stringify(fontSize.value))
    localStorage.setItem('pref_theme', JSON.stringify(themeColor.value))
    localStorage.setItem('pref_color_mode', JSON.stringify(colorMode.value))
    localStorage.setItem('pref_msg_notify', JSON.stringify(messageNotify.value))
    localStorage.setItem('pref_email_digest', JSON.stringify(emailDigest.value))
    applyToDocument()
  }

  function toggleColorMode() {
    colorMode.value = colorMode.value === 'light' ? 'dark' : 'light'
    savePrefs()
  }

  watch([fontSize, themeColor, colorMode], () => savePrefs())

  applyToDocument()

  return {
    fontSize,
    themeColor,
    colorMode,
    messageNotify,
    emailDigest,
    fontSizeLabel: { default: '默认 (14px)', large: '较大 (16px)', xlarge: '更大 (18px)' },
    themeLabel: { blue: '海蓝', green: '翠绿', orange: '暖橙', purple: '紫韵' },
    savePrefs,
    toggleColorMode,
    applyToDocument,
  }
})
