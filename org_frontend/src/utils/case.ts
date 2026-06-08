function toCamelKey(key: string): string {
  // 支持 login_trend_7d → loginTrend7d（数字前的下划线也要转换）
  return key.replace(/_(\w)/g, (_, c) => c.toUpperCase())
}

function toSnakeKey(key: string): string {
  return key.replace(/[A-Z]/g, (c) => `_${c.toLowerCase()}`)
}

export function keysToCamel<T>(data: T): T {
  if (Array.isArray(data)) {
    return data.map((item) => keysToCamel(item)) as T
  }
  if (data !== null && typeof data === 'object' && !(data instanceof Date)) {
    return Object.fromEntries(
      Object.entries(data as Record<string, unknown>).map(([k, v]) => [toCamelKey(k), keysToCamel(v)])
    ) as T
  }
  return data
}

export function keysToSnake<T>(data: T): T {
  if (Array.isArray(data)) {
    return data.map((item) => keysToSnake(item)) as T
  }
  if (data !== null && typeof data === 'object' && !(data instanceof Date) && !(data instanceof File) && !(data instanceof Blob) && !(data instanceof FormData)) {
    return Object.fromEntries(
      Object.entries(data as Record<string, unknown>).map(([k, v]) => [toSnakeKey(k), keysToSnake(v)])
    ) as T
  }
  return data
}
