/** 登录令牌仅存 sessionStorage，关闭浏览器后需重新登录 */

const TOKEN_KEY = 'access_token'
const REFRESH_KEY = 'refresh_token'

/** 迁移：清除旧版 localStorage 中的令牌，避免打开站点自动进管理员 */
export function migrateAuthStorage() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(REFRESH_KEY)
}

export function getAccessToken(): string {
  return sessionStorage.getItem(TOKEN_KEY) || ''
}

export function getRefreshToken(): string {
  return sessionStorage.getItem(REFRESH_KEY) || ''
}

export function setTokens(access: string, refresh: string) {
  sessionStorage.setItem(TOKEN_KEY, access)
  sessionStorage.setItem(REFRESH_KEY, refresh)
}

export function clearTokens() {
  sessionStorage.removeItem(TOKEN_KEY)
  sessionStorage.removeItem(REFRESH_KEY)
}
