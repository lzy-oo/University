import { defineStore } from 'pinia'
import { ref } from 'vue'
import { configApi } from '@/api/config'
import { resolveMediaUrl } from '@/utils/media'

const DEFAULT_SITE_NAME = '组织架构管理系统'
const DEFAULT_FOOTER = '© 组织架构管理系统'

export const useSiteStore = defineStore('site', () => {
  const siteName = ref(DEFAULT_SITE_NAME)
  const siteLogo = ref('')
  const footerText = ref(DEFAULT_FOOTER)
  const loaded = ref(false)
  /** Logo URL 变更时递增，避免浏览器缓存同路径旧图 */
  const logoVersion = ref(0)

  const logoUrl = () => {
    const base = resolveMediaUrl(siteLogo.value)
    if (!base) return ''
    return `${base}${base.includes('?') ? '&' : '?'}v=${logoVersion.value}`
  }

  function applyDocumentTitle(pageTitle?: string) {
    document.title = pageTitle ? `${pageTitle} - ${siteName.value}` : siteName.value
    applyFavicon(logoUrl())
  }

  function applyFavicon(url: string) {
    let link = document.querySelector<HTMLLinkElement>('link[rel="icon"]')
    if (!link) {
      link = document.createElement('link')
      link.rel = 'icon'
      document.head.appendChild(link)
    }
    link.href = url || '/favicon.svg'
    link.type = url ? 'image/png' : 'image/svg+xml'
  }

  async function loadBranding() {
    try {
      const res = await configApi.publicBranding()
      const data = res.data || {}
      if (data.siteName) siteName.value = data.siteName
      const nextLogo = data.siteLogo || ''
      if (nextLogo !== siteLogo.value) {
        siteLogo.value = nextLogo
        logoVersion.value += 1
      } else if (nextLogo) {
        logoVersion.value += 1
      } else {
        siteLogo.value = ''
      }
      if (data.footerText) footerText.value = data.footerText
      applyDocumentTitle()
    } catch {
      applyDocumentTitle()
    } finally {
      loaded.value = true
    }
  }

  return {
    siteName,
    siteLogo,
    footerText,
    loaded,
    logoUrl,
    loadBranding,
    applyDocumentTitle,
  }
})
