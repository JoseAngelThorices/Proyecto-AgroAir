import { useSensorDataTransform } from './useSensorDataTransform'

/**
 * Composable para lógica de negocio de procesamiento de datos de sensores
 * Responsabilidad ÚNICA: transformar y validar datos
 * ✅ FUNCIONES PURAS - NO crea instancias de UI
 * ✅ Retorna SOLO configuraciones de datos
 */
export function useSensorAnalytics() {
  /**
   * Procesa los datos de sensores y prepara configuraciones
   * ✅ RETORNA chartConfigs (datos planos), NO instancias Histogram
   * 
   * @param {Object} data - Datos de sensores del backend
   * @returns {Object} { measures, chartConfigs }
   */
  const processSensorData = (data) => {
    const { filterBlacklistedSeries, transformHydroponicData, applyIrrigationColors } = useSensorDataTransform()

    // Guardar measures originales
    const originalMeasures = data.measures || []

    // Filtrar series no deseadas
    const filteredMeasures = filterBlacklistedSeries(originalMeasures)

    // Aplicar transformaciones específicas
    const transformedMeasures = filteredMeasures.map(m => {
      if (m.code === 'volumen_hydroponic') return transformHydroponicData(m)
      if (m.code === 'irrigation') return applyIrrigationColors(m)
      return m
    })

    // ✅ NUEVO: Preparar configuraciones de charts (DATOS, no instancias)
    const chartConfigs = prepareChartConfigs(transformedMeasures)

    // ✅ RETORNAR solo datos
    return {
      measures: originalMeasures,
      chartConfigs  // ✅ Array de objetos planos
    }
  }

  /**
   * Prepara configuraciones de charts para los wrappers Vue
   * ✅ Función pura - retorna objetos de configuración
   * ❌ NO crea instancias de Histogram
   * 
   * @param {Array} measures - Measures procesadas
   * @returns {Array} Array de configuraciones para HistogramChart
   */
  const prepareChartConfigs = (measures) => {
    return measures
      .filter(measure => measure.series && measure.series.length > 0)
      .map(measure => ({
        // ✅ Formato compatible con HistogramChart wrapper
        name: measure.name,
        code: measure.code,
        unit: measure.unit,
        format: measure.format,
        dateFormat: measure.dateFormat,
        min: measure.min,
        max: measure.max,
        color: measure.color,
        series: measure.series,
        // ✅ Metadatos adicionales si son necesarios
        id: measure.id || measure.code,
        group: 'sensors'
      }))
  }

  /**
   * Valida si un measure tiene datos suficientes
   * ✅ Business logic pura
   */
  const isValidMeasure = (measure) => {
    return measure && 
           measure.series && 
           Array.isArray(measure.series) && 
           measure.series.length > 0 &&
           measure.series.some(s => s.data && s.data.length > 0)
  }

  /**
   * Actualiza configuraciones existentes con nuevos datos
   * ✅ Para real-time updates
   */
  const updateChartConfigs = (existingConfigs, newMeasures) => {
    return existingConfigs.map(config => {
      const newMeasure = newMeasures.find(m => m.code === config.code)
      
      if (newMeasure && newMeasure.series) {
        return {
          ...config,
          series: newMeasure.series
        }
      }
      
      return config
    })
  }

  // ===== RETURN =====
  return {
    processSensorData,
    prepareChartConfigs,
    isValidMeasure,
    updateChartConfigs
  }
}