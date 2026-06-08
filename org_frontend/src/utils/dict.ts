import { dictDataApi } from '@/api/dict'
import type { DictOption } from '@/types/dict'

const cache = new Map<string, DictOption[]>()

/** 按类型编码加载字典选项（带内存缓存） */
export async function loadDictOptions(typeCode: string, refresh = false): Promise<DictOption[]> {
  if (!refresh && cache.has(typeCode)) {
    return cache.get(typeCode)!
  }
  const res = await dictDataApi.byType(typeCode)
  const list = res.data || []
  cache.set(typeCode, list)
  return list
}

export function clearDictCache(typeCode?: string) {
  if (typeCode) cache.delete(typeCode)
  else cache.clear()
}

export function dictLabel(options: DictOption[], value: string | number) {
  const v = String(value)
  return options.find((o) => o.value === v)?.label ?? v
}
