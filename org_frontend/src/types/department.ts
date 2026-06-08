export interface Department {
  id: number
  deptName: string
  deptCode?: string
  description?: string
  allowJoin?: number
  autoApprove?: number
  parent?: number | null
  parentId?: number | null
  parentName?: string
  leaderId?: number | null
  leaderName?: string
  leaderUsername?: string
  phone: string
  email: string
  sortOrder: number
  status: number
  userCount?: number
  adminCount?: number
  children: Department[]
  createTime?: string
}

export interface DeptForm {
  deptName: string
  deptCode?: string
  description?: string
  allowJoin?: number
  autoApprove?: number
  parentId: number | null
  leaderId: number | null
  phone: string
  email: string
  sortOrder: number
  status: number
}

export interface DeptLeaderCandidate {
  id: number
  username: string
  realName: string
  nickname: string
  displayName: string
  departmentId: number | null
  departmentName: string
}

export interface DeptStats {
  total: number
  enabled: number
  disabled: number
  userCount: number
  unassignedCount?: number
  /** 为 true 时表示仅统计/展示可管理范围内的部门 */
  scoped?: boolean
}

export interface DeptRoleInfo {
  id: number
  roleName: string
  roleCode: string
}

export interface DeptMember {
  id: number
  username: string
  nickname: string
  realName?: string
  telephone: string
  email: string
  status: number
  isSuperuser?: boolean
  roles?: DeptRoleInfo[]
}

export type DeptAdmin = DeptMember

export interface DeptMemberCandidate {
  id: number
  username: string
  nickname: string
  realName?: string
  departmentId: number | null
  departmentName?: string
}

export interface DeptJoinOption {
  id: number
  deptName: string
  deptCode?: string
  parentName?: string
  autoApprove?: number
}

export interface DeptJoinRequest {
  id: number
  departmentId: number
  deptName?: string
  userId?: number
  username?: string
  nickname?: string
  reason: string
  status: number
  remark: string
  createTime: string
  handleTime?: string | null
}

/** @deprecated 使用 DeptMember */
export interface DeptUser {
  id: number
  username: string
  nickname: string
  telephone: string
  email: string
  status: number
}
