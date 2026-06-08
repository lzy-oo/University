export interface Menu {
  id: number
  parent?: number | null
  parentId?: number | null
  menuName: string
  path: string
  component: string
  icon: string
  menuType: number
  visible: number
  isFrame: number
  permission: string
  sortOrder: number
  status: number
  children: Menu[]
}

export interface MenuForm {
  parentId: number
  menuName: string
  path: string
  component: string
  icon: string
  menuType: number
  visible: number
  isFrame: number
  permission: string
  status: number
}

export interface MenuOption {
  id: number
  parentId: number
  menuName: string
  children: MenuOption[]
}
