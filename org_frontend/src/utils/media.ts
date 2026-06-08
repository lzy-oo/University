/** 将后端返回的 /media/... 路径转为可访问地址（开发环境走 Vite 代理） */
export function resolveMediaUrl(url?: string | null): string {
  if (!url) return ''
  const trimmed = url.trim()
  if (/^javascript:/i.test(trimmed) || /^data:/i.test(trimmed)) return ''
  if (trimmed.startsWith('http://') || trimmed.startsWith('https://')) {
    return trimmed
  }
  if (trimmed.startsWith('/media/')) return trimmed
  if (trimmed.startsWith('media/')) return `/${trimmed}`
  return ''
}
