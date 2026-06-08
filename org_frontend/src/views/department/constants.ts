/** 虚拟节点：暂无部门（department_id 为空的用户） */
export const DEPT_UNASSIGNED_KEY = 'unassigned' as const

export type DeptTreeSelectKey = number | typeof DEPT_UNASSIGNED_KEY

export function isUnassignedKey(key: DeptTreeSelectKey | null | undefined): key is typeof DEPT_UNASSIGNED_KEY {
  return key === DEPT_UNASSIGNED_KEY
}
