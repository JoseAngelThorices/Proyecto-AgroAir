import * as XLSX from 'xlsx'
export const useExcelExport = () => {
  const exportToExcel = ({ data, filename='export.xlsx', sheetName='Data', headers } = {}) => {
    const ws = headers?.length
      ? XLSX.utils.aoa_to_sheet([headers, ...data.map(r => headers.map(h => r?.[h]))])
      : (Array.isArray(data?.[0]) ? XLSX.utils.aoa_to_sheet(data) : XLSX.utils.json_to_sheet(data || []))
    const wb = XLSX.utils.book_new()
    XLSX.utils.book_append_sheet(wb, ws, sheetName)
    XLSX.writeFile(wb, filename)
  }
  return { exportToExcel }
}
