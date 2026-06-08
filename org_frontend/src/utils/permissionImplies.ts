/** 与后端 permissions_util.PERMISSION_IMPLIES 保持一致 */
export const PERMISSION_IMPLIES: Record<string, string[]> = {
  'dept:edit': ['dept:member:edit', 'dept:admin:edit', 'dept:join:approve'],
}

export function permissionImpliedBy(
  code: string,
  held: Set<string> | string[],
): boolean {
  const set = held instanceof Set ? held : new Set(held)
  for (const [parent, children] of Object.entries(PERMISSION_IMPLIES)) {
    if (children.includes(code) && set.has(parent)) return true
  }
  return false
}
