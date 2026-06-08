export interface DictType {
  id: number
  dictName: string
  dictType: string
  description: string
  status: number
  dataCount?: number
  createTime: string
}

export interface DictData {
  id: number
  dictTypeId: number
  dictTypeCode?: string
  dictTypeName?: string
  dictLabel: string
  dictValue: string
  sortOrder: number
  status: number
  cssClass: string
  isDefault: boolean
  remark: string
  createTime: string
}

export interface DictTypeForm {
  dictName: string
  dictType: string
  description: string
  status: number
}

export interface DictDataForm {
  dictTypeId: number
  dictLabel: string
  dictValue: string
  sortOrder: number
  status: number
  cssClass: string
  isDefault: boolean
  remark: string
}

export interface DictStats {
  typeTotal: number
  typeEnabled: number
  dataTotal: number
  dataEnabled: number
}

export interface DictOption {
  label: string
  value: string
  cssClass?: string
  isDefault?: boolean
}

export const CSS_CLASS_OPTIONS = [
  { label: '默认', value: '' },
  { label: 'primary', value: 'primary' },
  { label: 'success', value: 'success' },
  { label: 'warning', value: 'warning' },
  { label: 'danger', value: 'danger' },
  { label: 'info', value: 'info' },
]
