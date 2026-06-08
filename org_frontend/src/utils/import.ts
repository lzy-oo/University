import * as XLSX from 'xlsx'

export interface ImportOptions {
  requiredFields: string[]
  fieldMap: Record<string, string>
}

export function parseExcel<T extends Record<string, any>>(
  file: File,
  options: ImportOptions
): Promise<{ data: T[]; errors: { row: number; message: string }[] }> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = (e) => {
      try {
        const workbook = XLSX.read(e.target?.result, { type: 'binary' })
        const sheet = workbook.Sheets[workbook.SheetNames[0]]
        const rows = XLSX.utils.sheet_to_json<any[]>(sheet, { header: 1 })
        
        if (rows.length < 2) {
          resolve({ data: [], errors: [] })
          return
        }
        
        const headers: string[] = rows[0]
        const colMap: Record<number, string> = {}
        headers.forEach((h, i) => {
          if (options.fieldMap[h]) colMap[i] = options.fieldMap[h]
        })
        
        const data: T[] = []
        const errors: { row: number; message: string }[] = []
        
        for (let i = 1; i < rows.length; i++) {
          const row = rows[i]
          if (!row || row.every((c: any) => c == null)) continue
          
          const record: any = {}
          Object.entries(colMap).forEach(([colIdx, field]) => {
            record[field] = row[Number(colIdx)]
          })
          
          const missing = options.requiredFields.filter(f => !record[f])
          if (missing.length > 0) {
            errors.push({ row: i + 1, message: `缺少必填字段: ${missing.join(', ')}` })
            continue
          }
          
          data.push(record as T)
        }
        
        resolve({ data, errors })
      } catch (err) {
        reject(err)
      }
    }
    reader.onerror = reject
    reader.readAsBinaryString(file)
  })
}
