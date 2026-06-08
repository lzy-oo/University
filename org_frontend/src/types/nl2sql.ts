export interface Nl2sqlModel {
  id: number
  modelName: string
  provider: 'remote' | 'ollama'
  apiBase: string
  hasApiKey?: boolean
  modelPurpose: string
  temperature: number
  maxTokens: number
  isDefault: boolean
  status: number
  remark: string
  createTime?: string
  updateTime?: string
}

export interface Nl2sqlModelForm {
  modelName: string
  provider: string
  apiBase: string
  apiKey?: string
  modelPurpose: string
  temperature: number
  maxTokens: number
  isDefault: boolean
  status: number
  remark: string
}

export interface Nl2sqlDatasource {
  id: number
  dsName: string
  dbType: string
  host: string
  port: number
  databaseName: string
  username: string
  hasPassword: boolean
  tableWhitelist: string[]
  status: number
  lastTestAt?: string
  lastTestOk: boolean
}

export interface Nl2sqlDatasourceForm {
  dsName: string
  dbType: string
  host: string
  port: number
  databaseName: string
  username: string
  password?: string
  tableWhitelist: string[]
  status: number
}

export interface Nl2sqlHistory {
  id: number
  question: string
  generatedSql: string
  chartType: string
  status: number
  rowCount: number
  durationMs: number
  errorMsg: string
  isFavorite: boolean
  createTime: string
  datasource?: number
  datasourceName?: string
  model?: number
  modelName?: string
  resultPreview?: {
    columns: string[]
    rows: unknown[][]
    analysis?: string
    suggestFollowups?: string[]
  }
}

export interface Nl2sqlExecuteResult {
  sql: string
  columns: string[]
  rows: unknown[][]
  chartType: string
  rowCount: number
  durationMs: number
  historyId: number
  analysis?: string
  suggestFollowups?: string[]
}

export type ChartType = 'bar' | 'line' | 'pie' | 'table'

export interface Nl2sqlSemantic {
  id: number
  datasource: number
  datasourceName?: string
  tableName: string
  columnName: string
  alias: string
  description: string
  visibleToLlm: boolean
  sortOrder: number
  createTime?: string
}

export interface Nl2sqlAuditRule {
  id: number
  ruleName: string
  ruleType: 'table_deny' | 'column_deny' | 'max_rows'
  ruleValue: string
  status: number
  remark: string
  createTime?: string
  updateTime?: string
}

export interface Nl2sqlAuditRuleForm {
  ruleName: string
  ruleType: string
  ruleValue: string
  status: number
  remark: string
}

export interface Nl2sqlBoardWidget {
  id: number
  title: string
  question: string
  generatedSql: string
  chartType: string
  resultPreview: { columns: string[]; rows: unknown[][] }
  rowCount: number
  sortOrder: number
  status: number
  lastRefreshAt?: string
  datasource?: number
  datasourceName?: string
  model?: number
  history?: number
}

export interface Nl2sqlSemanticForm {
  datasource: number
  tableName: string
  columnName: string
  alias: string
  description: string
  visibleToLlm: boolean
  sortOrder: number
}
