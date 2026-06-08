export interface Permission {
  id: number
  parentId?: number | null
  parent?: number | null
  permissionName: string
  permissionCode: string
  permissionType: number
  menu?: number | null
  menuName?: string
  apiPath: string
  description: string
  sortOrder: number
  status: number
  createTime: string
  children?: Permission[]
}

export interface PermissionForm {
  parentId?: number | null
  permissionName: string
  permissionCode: string
  permissionType: number
  menuId?: number | null
  apiPath: string
  description: string
  sortOrder: number
  status: number
}
