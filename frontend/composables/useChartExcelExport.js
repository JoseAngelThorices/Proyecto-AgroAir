import dayjs from 'dayjs'
import utc from 'dayjs/plugin/utc'
import * as XLSX from 'xlsx'

dayjs.extend(utc)

/**
 * Composable para exportar datos de gráficos a Excel
 */
export const useChartExcelExport = () => {
  /**
   * Exporta los datos de un gráfico a Excel
   * @param {Object} chartData - Datos del gráfico { name, series, unit, dateFormat }
   * @param {string} filename - Nombre del archivo (sin extensión)
   */
  const exportChartToExcel = ({ chartData, filename = 'chart-data' }) => {
    if (!chartData || !chartData.series || chartData.series.length === 0) {
      console.warn('No hay datos para exportar')
      return
    }

    try {
      // Crear un array de datos con todas las series
      const allData = []
      
      // Recopilar todos los timestamps únicos
      const timestampsSet = new Set()
      chartData.series.forEach(serie => {
        serie.data.forEach(point => {
          const timestamp = point.value ? point.value[0] : point[0]
          if (timestamp) {
            timestampsSet.add(timestamp)
          }
        })
      })
      
      // Ordenar timestamps
      const sortedTimestamps = Array.from(timestampsSet).sort((a, b) => a - b)
      
      // Crear mapa de datos por serie
      const seriesDataMaps = chartData.series.map(serie => {
        const dataMap = new Map()
        serie.data.forEach(point => {
          const timestamp = point.value ? point.value[0] : point[0]
          const value = point.value ? point.value[1] : point[1]
          if (timestamp !== undefined && value !== undefined) {
            dataMap.set(timestamp, value)
          }
        })
        return { name: serie.name, dataMap }
      })
      
      // Construir filas con todos los datos
      sortedTimestamps.forEach(timestamp => {
        const row = {}
        
        // Formatear fecha según el formato del gráfico
        let ms = timestamp
        if (Number(timestamp) < 1e12) ms = Number(timestamp) * 1000
        const date = dayjs.utc(ms)
        
        if (chartData.dateFormat === 'time') {
          row['Fecha y Hora'] = date.format('DD/MM/YYYY HH:mm')
        } else {
          row['Fecha'] = date.format('DD/MM/YYYY')
        }
        
        // Añadir valores de cada serie
        seriesDataMaps.forEach(({ name, dataMap }) => {
          const columnName = chartData.unit ? `${name} (${chartData.unit})` : name
          row[columnName] = dataMap.get(timestamp) ?? ''
        })
        
        allData.push(row)
      })
      
      // Crear worksheet
      const ws = XLSX.utils.json_to_sheet(allData)
      
      // Ajustar anchos de columna
      const columnWidths = Object.keys(allData[0] || {}).map(key => ({
        wch: Math.max(key.length, 15)
      }))
      ws['!cols'] = columnWidths
      
      // Crear workbook
      const wb = XLSX.utils.book_new()
      const sheetName = chartData.name || 'Datos'
      XLSX.utils.book_append_sheet(wb, ws, sheetName.substring(0, 31)) // Límite de Excel: 31 caracteres
      
      // Descargar archivo
      XLSX.writeFile(wb, `${filename}.xlsx`)
    } catch (error) {
      console.error('Error al exportar a Excel:', error)
    }
  }

  return {
    exportChartToExcel
  }
}
