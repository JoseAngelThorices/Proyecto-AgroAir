/**
 * Utilidades para el manejo de datos de sensores
 */

/**
 * Detecta el tipo de sensor basado en la información disponible
 * @param {object} serie - Serie de datos del sensor
 * @param {Array} measures - Lista de measures disponibles
 * @returns {string|null} Tipo de sensor detectado
 */
export function detectSensorType(serie, measures = []) {
  // Prioridad 1: metadatos explícitos del backend
  if (serie.sensor_type) return String(serie.sensor_type)
  if (serie.meta && serie.meta.sensor_type) return String(serie.meta.sensor_type)

  // Prioridad 2: información de sensor desde el nodo
  if (serie.sensorInfo && serie.sensorInfo.sensor_type) {
    return String(serie.sensorInfo.sensor_type)
  }

  // Prioridad 3: buscar en las measures por el código del chart
  if (serie.code) {
    return String(serie.code)
  }

  // Prioridad 4: inferir desde el chart padre
  if (measures && Array.isArray(measures)) {
    for (const measure of measures) {
      if (measure.series && Array.isArray(measure.series)) {
        const foundSerie = measure.series.find(s => s.name === serie.name)
        if (foundSerie) {
          return String(measure.code)
        }
      }
    }
  }

  // Prioridad 5: evitar confundir con tipos de gráfico de ECharts
  const chartTypes = new Set(['line','bar','scatter','pie','gauge','heatmap','candlestick','boxplot','graph','sankey','funnel','radar'])
  if (serie.type && !chartTypes.has(String(serie.type).toLowerCase())) {
    return String(serie.type)
  }

  // Prioridad 6: inferencia por nombre de la serie
  return inferSensorTypeFromName(serie.name)
}

/**
 * Infere el tipo de sensor basado en el nombre
 * @param {string} name - Nombre de la serie
 * @returns {string|null} Tipo inferido
 */
export function inferSensorTypeFromName(name) {
  if (!name) return null

  const nameLower = name.toString().toLowerCase()

  // Excluir nombres que claramente no son tipos de sensores
  const nonSensorNames = ['min', 'max', 'avg', 'average', 'promedio', 'media', 'suma', 'total']
  if (nonSensorNames.includes(nameLower)) {
    return null
  }

  // Excluir nombres que parecen códigos de nodos
  if (/^[a-z]+_[a-z]+_[a-z]+$/i.test(nameLower)) {
    return null
  }

  const patterns = [
    { keywords: ['spraying-irrigation-community'], type: 'spraying-irrigation-community' },
    { keywords: ['spraying'], type: 'spraying-irrigation' },
    { keywords: ['irrigation-community'], type: 'irrigation-community' },
    { keywords: ['hydroponic', 'hidropon'], type: 'volumen_hydroponic' },
    { keywords: ['conductivity_drainage', 'conductividad_drenaje'], type: 'conductivity_drainage' },
    { keywords: ['conductivity', 'conductividad'], type: 'conductivity' },
    { keywords: ['volumen'], type: 'volumen' },
    { keywords: ['caudal'], type: 'caudal' },
    { keywords: ['temperatura', 'temperature', 'temp'], type: 'temperatura' },
    { keywords: ['humedad', 'humidity', 'humed'], type: 'humedad' },
    { keywords: ['presion', 'pressure', 'pres'], type: 'presion' },
    { keywords: ['irradiance', 'irradiancia'], type: 'irradiance' },
    { keywords: ['evapotranspiration', 'evapotranspiracion'], type: 'evapotranspiration' },
    { keywords: ['salt', 'salinidad'], type: 'salt' },
    { keywords: ['irrigation', 'riego'], type: 'irrigation' },
    { keywords: ['drainage', 'drenaje'], type: 'drainage' }
  ]

  for (const pattern of patterns) {
    if (pattern.keywords.some(keyword => nameLower.includes(keyword))) {
      return pattern.type
    }
  }

  return null
}

/**
 * Filtra series no deseadas de los datos
 * @param {Array} measures - Measures a filtrar
 * @returns {Array} Measures filtradas
 */
export function filterUndesiredSeries(measures) {
  if (!Array.isArray(measures)) return []

  return measures
    .map(measure => ({
      ...measure,
      series: measure.series.filter(serie =>
        serie.name !== "cr120 " &&
        !serie.name.includes("cr58") &&
        !serie.name.includes("Zona 2")
      )
    }))
    .filter(measure => measure.series.length > 0)
}

/**
 * Crea opciones de filtro basadas en measures
 * @param {Array} measures - Measures disponibles
 * @returns {Array} Opciones de filtro ordenadas
 */
export function createFilterOptions(measures) {
  const sensorTypesMap = new Map()

  if (measures && Array.isArray(measures)) {
    measures.forEach(measure => {
      if (measure && measure.code && measure.name) {
        sensorTypesMap.set(String(measure.code), String(measure.name))
      }
    })
  }

  return Array.from(sensorTypesMap.entries())
    .map(([code, name]) => ({
      value: code,
      label: name
    }))
    .sort((a, b) => a.label.localeCompare(b.label))
}

/**
 * Inicializa el mapa de selección de tipos
 * @param {Array} options - Opciones disponibles
 * @param {object} currentMap - Mapa actual
 * @returns {object} Mapa actualizado
 */
export function initializeSelectionMap(options, currentMap = {}) {
  const newMap = { ...currentMap }
  const currentKeys = Object.keys(newMap)
  const newSensorTypes = options.map(opt => opt.value)

  // Agregar nuevos tipos como activos
  newSensorTypes.forEach(sensorType => {
    if (!currentKeys.includes(sensorType)) {
      newMap[sensorType] = true
    }
  })

  // Limpiar tipos que ya no están disponibles
  currentKeys.forEach(key => {
    if (!newSensorTypes.includes(key)) {
      delete newMap[key]
    }
  })

  return newMap
}

/**
 * Verifica si hay algún tipo seleccionado en el mapa
 * @param {object} selectionMap - Mapa de selección
 * @returns {boolean} True si hay selecciones
 */
export function hasSelectedTypes(selectionMap) {
  return Object.values(selectionMap).some(v => v)
}

/**
 * Aplica filtro de tipos a los gráficos
 * @param {Array} charts - Gráficos a filtrar
 * @param {Array} activeTypes - Tipos activos
 * @returns {Array} Gráficos filtrados
 */
export function applyTypeFilter(charts, activeTypes) {
  if (!Array.isArray(charts) || charts.length === 0) {
    return null
  }

  if (!activeTypes || activeTypes.length === 0) {
    return null // Mostrar todos
  }

  return charts
    .map(chart => {
      const chartCode = chart.code

      if (!chartCode || !activeTypes.includes(chartCode)) {
        return null
      }

      // Clonar chart de forma segura
      return {
        ...chart,
        options: {
          ...chart.options,
          series: chart.options?.series || []
        }
      }
    })
    .filter(chart => chart !== null)
}

/**
 * Función auxiliar para modificar colores (shade)
 * @param {string} color - Color en formato hex
 * @param {number} percent - Porcentaje de modificación
 * @returns {string} Color modificado
 */
export function shadeColor(color, percent) {
  const num = parseInt(color.replace("#", ""), 16)
  const amt = Math.round(2.55 * percent)
  const R = (num >> 16) + amt
  const G = (num >> 8 & 0x00FF) + amt
  const B = (num & 0x0000FF) + amt
  return "#" + (0x1000000 + (R < 255 ? R < 1 ? 0 : R : 255) * 0x10000 +
    (G < 255 ? G < 1 ? 0 : G : 255) * 0x100 +
    (B < 255 ? B < 1 ? 0 : B : 255)).toString(16).slice(1)
}