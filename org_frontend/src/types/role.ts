export interface Role {
  id: number
  roleName: string
  roleCode: string
  description: string
  sortOrder: number
  status: number
  createTime: string
  userCount?: number
  menuCount?: number
  permissionCount?: number
}

export interface RoleStats {
  total: number
  enabled: number
  linkedUsers: number
}

export interface RoleForm {
  roleName: string
  roleCode: string
  description: string
  sortOrder?: number
  status: number
}
