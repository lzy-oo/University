import * as XLSX from 'xlsx'

export function exportExcel<T extends Record<string, any>>(
  headers: string[],
  keys: string[],
  data: T[],
  filename: string = '导出数据'
) {
  const sheetData = data.map(row => {
    return keys.map(key => {
      const val = row[key]
      if (Array.isArray(val)) return val.join(', ')
      return val ?? ''
    })
  })
  
  const worksheet = XLSX.utils.aoa_to_sheet([headers, ...sheetData])
  const workbook = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(workbook, worksheet, 'Sheet1')
  XLSX.writeFile(workbook, `${filename}.xlsx`)
}
