/**
 * Utilidades puras para charts
 * @module charts/utils/chartHelpers
 */

/**
 * Extrae el valor mínimo de una serie de datos
 * @param {Array} series - Array de datos con formato [{value: [timestamp, value]}]
 * @returns {number} Valor mínimo encontrado
 */
export function getMinValue(series) {
  return series.reduce(
    (min, e) => ((e.value[1] !== null) && (e.value[1] < min) ? e.value[1] : min),
    Number.MAX_SAFE_INTEGER
  )
}

/**
 * Extrae el valor máximo de una serie de datos
 * @param {Array} series - Array de datos con formato [{value: [timestamp, value]}]
 * @returns {number} Valor máximo encontrado
 */
export function getMaxValue(series) {
  return series.reduce(
    (max, e) => ((e.value[1] !== null) && (e.value[1] > max) ? e.value[1] : max),
    Number.MIN_SAFE_INTEGER
  )
}

/**
 * Detecta si un chart está en modo comparación (múltiples series del mismo tipo)
 * @param {Object} chart - Objeto de chart con series
 * @returns {boolean} True si está en modo comparación
 */
export function isComparisonMode(chart) {
  if (!chart.series || chart.series.length <= 1) return false
  
  const chartType = chart.series[0]?.chart_type || 'line'
  const seriesOfSameType = chart.series.filter(s => (s.chart_type || 'line') === chartType)
  
  return seriesOfSameType.length > 1
}

/**
 * Extrae zonas únicas de series de humidity
 * @param {Array} series - Array de series
 * @returns {Map} Mapa de zonas con sus profundidades
 */
export function extractHumidityZones(series) {
  const zonesMap = new Map()
  
  series.forEach((serie, idx) => {
    // Intentar varios patrones de formato
    let zoneMatch = serie.name.match(/(?:10cm|30cm)\s+-\s+(.+)/i)
    if (!zoneMatch) {
      zoneMatch = serie.name.match(/(?:10\s*cm|30\s*cm)\s+(.+)/i)
    }
    
    const depthMatch = serie.name.match(/^(10\s*cm|30\s*cm)/i)
    const depth = depthMatch ? depthMatch[1].toLowerCase().replace(/\s/g, '') : null
    
    if (zoneMatch && depth) {
      const zoneName = zoneMatch[1].trim()
      if (!zonesMap.has(zoneName)) {
        zonesMap.set(zoneName, { '10cm': null, '30cm': null })
      }
      zonesMap.get(zoneName)[depth] = idx
    }
  })
  
  return zonesMap
}

/**
 * Calcula el rango de fechas de un chart
 * @param {Object} chart - Objeto de chart con series
 * @returns {{fromDate: number, toDate: number}} Rango de fechas en timestamps
 */
export function getDateRange(chart) {
  const fromDate = Math.min(...chart.series.map(s => (
    s.data.length > 0 ? s.data[0].value[0] : Number.MAX_SAFE_INTEGER
  )))
  
  const toDate = Math.max(...chart.series.map(s => (
    s.data.length > 0 ? s.data[s.data.length - 1].value[0] : Number.MIN_SAFE_INTEGER
  )))
  
  return { fromDate, toDate }
}

/**
 * Filtra valores duplicados de un array
 * @param {Array} array - Array con posibles duplicados
 * @returns {Array} Array sin duplicados
 */
export function removeDuplicates(array) {
  return array.filter((item, index) => array.indexOf(item) === index)
}
