export interface User {
  id: number
  username: string
  nickname: string
  realName: string
  gender: number
  email: string
  telephone: string
  departmentId: number | null
  departmentName: string
  avatar: string
  isSuperuser?: boolean
  status: number
  roles: RoleInfo[]
  createTime: string
  lastLoginTime: string
}

export interface RoleInfo {
  id: number
  roleName: string
  roleCode: string
}

export interface UserCreateForm {
  username: string
  nickname: string
  realName: string
  gender?: number
  email: string
  telephone: string
  departmentId: number | null
  roleIds: number[]
  status: number
  password?: string
}

export interface LoginForm {
  username: string
  password: string
}

export interface LoginResult {
  accessToken: string
  refreshToken: string
  user: UserInfo
}

export interface UserInfo {
  id: number
  username: string
  nickname: string
  avatar: string
  roles: string[]
  /** 角色中文名，用于顶栏/个人中心展示 */
  roleNames?: string[]
  permissions: string[]
  /** 批量导入模板密码等场景须首次登录改密 */
  mustChangePassword?: boolean
}

export interface UserProfile extends UserInfo {
  realName?: string
  email?: string
  telephone?: string
  position?: string
  online?: boolean
  departmentId?: number | null
  departmentName?: string
  roleNames?: string[]
  createTime?: string
  lastLoginTime?: string | null
}

export interface UserStats {
  scoped?: boolean
  scopeEmpty?: boolean
  total: number
  enabled: number
  withRole: number
  noRole: number
}
