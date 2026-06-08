/** 将树形数据扁平化 */
export function flattenTree<T extends { children?: T[] }>(
  nodes: T[],
  childrenKey: keyof T = 'children' as keyof T
): T[] {
  const result: T[] = []
  const walk = (items: T[]) => {
    for (const item of items) {
      result.push(item)
      const children = item[childrenKey] as T[] | undefined
      if (children?.length) walk(children)
    }
  }
  walk(nodes)
  return result
}

/** 勾选菜单时补全全部上级目录 ID */
export function expandMenuIdsWithAncestors(
  nodes: { id: number; parentId?: number | null; parent?: number | null }[],
  ids: number[]
): number[] {
  const parentOf = new Map<number, number | null>()
  for (const n of nodes) {
    parentOf.set(n.id, n.parentId ?? n.parent ?? null)
  }
  const result = new Set(ids)
  for (const id of ids) {
    let pid = parentOf.get(id)
    while (pid) {
      result.add(pid)
      pid = parentOf.get(pid) ?? null
    }
  }
  return [...result]
}

/** 收集节点及其全部子孙 ID */
export function collectSubtreeIds<T extends { id: number; children?: T[] }>(node: T): number[] {
  const ids = [node.id]
  for (const child of node.children || []) {
    ids.push(...collectSubtreeIds(child))
  }
  return ids
}

/** 按已选 ID 拆成左右两棵展示树 */
export function partitionMenuTree<T extends { id: number; children?: T[] }>(
  nodes: T[],
  selectedSet: Set<number>
): { left: T[]; right: T[] } {
  const buildRight = (list: T[]): T[] => {
    const out: T[] = []
    for (const n of list) {
      if (selectedSet.has(n.id)) {
        const children = n.children?.length ? buildRight(n.children) : []
        out.push({ ...n, children })
      } else if (n.children?.length) {
        const children = buildRight(n.children)
        if (children.length) out.push(...children)
      }
    }
    return out
  }

  const buildLeft = (list: T[]): T[] => {
    const out: T[] = []
    for (const n of list) {
      if (!selectedSet.has(n.id)) {
        const children = n.children?.length ? buildLeft(n.children) : []
        out.push({ ...n, children })
      } else if (n.children?.length) {
        const children = buildLeft(n.children)
        if (children.length) out.push({ ...n, children })
      }
    }
    return out
  }

  return { left: buildLeft(nodes), right: buildRight(nodes) }
}

/** 过滤树（保留匹配节点及其祖先链） */
export function filterMenuTree<T extends { menuName: string; path?: string; children?: T[] }>(
  nodes: T[],
  keyword: string
): T[] {
  const k = keyword.trim().toLowerCase()
  if (!k) return nodes
  const walk = (list: T[]): T[] => {
    const out: T[] = []
    for (const n of list) {
      const children = n.children?.length ? walk(n.children) : []
      const match =
        n.menuName.toLowerCase().includes(k) || (n.path || '').toLowerCase().includes(k)
      if (match || children.length) out.push({ ...n, children })
    }
    return out
  }
  return walk(nodes)
}

/** 由路由路径生成路由名称 */
export function pathToRouteName(path?: string): string {
  if (!path) return ''
  return path.replace(/^\//, '').replace(/\//g, '_') || ''
}
