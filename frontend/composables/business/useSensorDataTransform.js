/**
 * Composable with pure transformation helpers for sensor data.
 * These functions are pure and testable — they were extracted from the
 * old SensorsPage logic to keep business rules in one place.
 */

import { shadeColor } from '@/utils/colors'

export function useSensorDataTransform() {
  const filterBlacklistedSeries = (measures = []) => {
    if (!Array.isArray(measures)) return []

    return measures.map((measure) => {
      const cloned = Object.assign({}, measure)
      if (!Array.isArray(cloned.series)) {
        cloned.series = []
        cloned.showChart = false
        return cloned
      }

      cloned.series = cloned.series.filter((serie) => {
        const name = (serie.name || '').toString()
        if (name === 'cr120 ') return false
        if (name.includes('cr58')) return false
        if (name.includes('Zona 2')) return false
        return true
      })

      // Si no quedan series, marcar como no mostrar gráfico
      if (cloned.series.length === 0) {
        cloned.showChart = false
      } else {
        cloned.showChart = true
      }

      return cloned
    })
  }

  const transformHydroponicData = (measure = {}) => {
    // Transform a volumen_hydroponic measure into a "Drenaje Hidropónico" measure
    const cloned = Object.assign({}, measure)
    cloned.name = cloned.name ? String(cloned.name).replace(/Hidropónico/i, 'Drenaje') : 'Drenaje Hidropónico'

    if (!Array.isArray(cloned.series)) return cloned

    // Keep only last 7 days
    const now = new Date()
    const sevenDaysAgo = new Date(now.getTime() - (7 * 24 * 60 * 60 * 1000))
    const sevenDaysAgoTimestamp = Math.floor(sevenDaysAgo.getTime() / 1000)

    cloned.series = cloned.series.map((serie) => {
      const s = Object.assign({}, serie)
      s.name = s.name ? String(s.name).replace(/Hidropónico/i, 'Drenaje') : s.name
      if (!Array.isArray(s.data)) return s

      s.data = s.data
        .filter(point => {
          // point.value expected as [timestamp, value]
          const ts = Array.isArray(point.value) ? point.value[0] : (point.name || 0)
          return ts >= sevenDaysAgoTimestamp
        })
        .map(point => {
          const eficiencia = Array.isArray(point.value) ? point.value[1] : (point.value || 0)
          const drenaje = 100 - (Number(eficiencia) || 0)
          const newPoint = Object.assign({}, point)
          newPoint.value = [ Array.isArray(point.value) ? point.value[0] : (point.name || 0), drenaje ]
          return newPoint
        })

      return s
    })

    return cloned
  }

  const applyIrrigationColors = (measure = {}) => {
    const cloned = Object.assign({}, measure)
    if (!Array.isArray(cloned.series)) return cloned

    // palette: two alternating colors
    const colors = [-0.5, 0.5]
    const palette = colors.map(p => shadeColor('#2563eb', p))

    cloned.series = cloned.series.map((serie) => {
      const s = Object.assign({}, serie)
      if (!Array.isArray(s.data)) return s

      let currentColorIndex = 0
      let previousDay = null

      s.data = s.data.map(point => {
        const ts = Array.isArray(point.value) ? point.value[0] : (point.name || 0)
        const date = new Date(ts * 1000)
        const day = date.getDate()
        if (previousDay !== null && day !== previousDay) {
          currentColorIndex = 1 - currentColorIndex
        }
        previousDay = day
        const newPoint = Object.assign({}, point)
        newPoint.itemStyle = Object.assign({}, newPoint.itemStyle || {}, { color: palette[currentColorIndex] })
        return newPoint
      })

      return s
    })

    return cloned
  }

  return {
    filterBlacklistedSeries,
    transformHydroponicData,
    applyIrrigationColors
  }
}

