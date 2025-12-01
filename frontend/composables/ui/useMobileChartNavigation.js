// composables/ui/useMobileChartNavigation.js
import { computed, ref, watch } from 'vue'

/**
 * Composable para navegación móvil de gráficos de sensores
 * Gestiona selección de tipo de sensor, zona y comparación de zonas
 */
export function useMobileChartNavigation() {
  // ===== STATE =====
  const selectedSensorType = ref('')
  const selectedZone = ref('')
  const comparisonZones = ref([]) // Array de zonas para comparar
  const showComparisonModal = ref(false)

  // ===== COMPUTED =====

  /**
   * Indica si hay zonas de comparación activas
   */
  const hasComparisonZones = computed(() => comparisonZones.value.length > 0)

  /**
   * Zonas disponibles para el tipo de sensor actual
   */
  const availableZones = computed(() => {
    // Este se calculará en base a los charts pasados
    return []
  })

  // ===== METHODS =====

  /**
   * Inicializa la navegación con los primeros valores disponibles
   */
  const initializeNavigation = (sensorTypes) => {
    if (sensorTypes && sensorTypes.length > 0 && !selectedSensorType.value) {
      const firstSensorType = sensorTypes[0]
      selectedSensorType.value = firstSensorType.code

      // Para el primer tipo de sensor, encontrar la primera zona disponible
      initializeZoneForSensorType(firstSensorType)
    }
  }

  /**
   * Inicializa la zona para un tipo de sensor específico
   */
  const initializeZoneForSensorType = (sensorType) => {
    if (!sensorType || !sensorType.charts) return

    // Para tipos como humidity que tienen múltiples profundidades por zona
    if (sensorType.code === 'humidity') {
      // Encontrar la primera zona disponible agrupando por invernadero
      const zoneGroups = {}
      let hasZoneNames = false

      sensorType.charts.forEach(chart => {
        chart.series.forEach(series => {
          // Extraer el nombre de la zona del series.name
          // Ej: "10cm invernadero 12" -> "invernadero 12"
          // Ej: "10 cm " -> sin zona (solo profundidad)
          const zoneMatch = series.name.match(/(?:10\s*cm|30\s*cm)\s+(.+)/i)
          const zoneName = zoneMatch ? zoneMatch[1].trim() : null
          
          if (zoneName) {
            hasZoneNames = true
          }
          
          // Para series que solo tienen profundidad, usar zona virtual
          const finalZoneName = zoneName || 'Zona única'

          if (!zoneGroups[finalZoneName]) {
            zoneGroups[finalZoneName] = true
          }
        })
      })

      const firstZone = Object.keys(zoneGroups)[0]
      if (firstZone) {
        selectedZone.value = firstZone
      }
    } else {
      // Para otros tipos, la primera zona es la primera serie del primer chart
      const firstChart = sensorType.charts[0]
      if (firstChart && firstChart.series && firstChart.series.length > 0) {
        selectedZone.value = firstChart.series[0].name
      }
    }
  }

  /**
   * Cambia el tipo de sensor seleccionado
   */
  const setSensorType = (sensorType, sensorTypes) => {
    selectedSensorType.value = sensorType

    // Reset zone selection when sensor type changes
    const sensorTypeData = sensorTypes.find(st => st.code === sensorType)
    if (sensorTypeData) {
      initializeZoneForSensorType(sensorTypeData)
    }

    // Clear comparison zones when changing sensor type
    comparisonZones.value = []
  }

  /**
   * Cambia la zona seleccionada
   */
  const setZone = (zone) => {
    selectedZone.value = zone
  }

  /**
   * Añade una zona para comparación (solo una zona adicional)
   */
  const addComparisonZone = (zone) => {
    // Solo permitir UNA zona de comparación adicional
    if (!comparisonZones.value.includes(zone) && zone !== selectedZone.value) {
      // Si ya hay una zona de comparación, reemplazarla
      comparisonZones.value = [zone]
    }
  }

  /**
   * Remueve una zona de comparación
   */
  const removeComparisonZone = (zone) => {
    const index = comparisonZones.value.indexOf(zone)
    if (index > -1) {
      comparisonZones.value.splice(index, 1)
    }
  }

  /**
   * Limpia todas las zonas de comparación
   */
  const clearComparisonZones = () => {
    comparisonZones.value = []
  }

  /**
   * Navega a la zona anterior
   */
  const goToPreviousZone = (charts) => {
    const currentChart = charts.find(c => c.code === selectedSensorType.value)
    if (!currentChart || !currentChart.series) return

    const currentIndex = currentChart.series.findIndex(s => s.name === selectedZone.value)
    if (currentIndex > 0) {
      selectedZone.value = currentChart.series[currentIndex - 1].name
    }
  }

  /**
   * Navega a la zona siguiente
   */
  const goToNextZone = (charts) => {
    const currentChart = charts.find(c => c.code === selectedSensorType.value)
    if (!currentChart || !currentChart.series) return

    const currentIndex = currentChart.series.findIndex(s => s.name === selectedZone.value)
    if (currentIndex < currentChart.series.length - 1) {
      selectedZone.value = currentChart.series[currentIndex + 1].name
    }
  }

  /**
   * Abre el modal de comparación
   * @param {Array} availableZones - Zonas disponibles para el tipo de sensor actual
   * @returns {Object} - { success: boolean, error?: string }
   */
  const openComparisonModal = (availableZones = []) => {
    // Validar que hay suficientes zonas para comparar (mínimo 2)
    if (availableZones.length < 2) {
      return {
        success: false,
        error: 'insufficient_zones',
        message: 'No hay suficientes zonas para comparar. Se necesitan al menos 2 zonas disponibles.'
      }
    }
    
    showComparisonModal.value = true
    return { success: true }
  }

  /**
   * Cierra el modal de comparación
   */
  const closeComparisonModal = () => {
    showComparisonModal.value = false
  }

  /**
   * Resetea la navegación
   */
  const resetNavigation = () => {
    selectedSensorType.value = ''
    selectedZone.value = ''
    comparisonZones.value = []
    showComparisonModal.value = false
  }

  // ===== WATCHERS =====

  /**
   * Actualiza navegación cuando cambian los sensor types
   */
  const watchCharts = (groupedSensorTypes) => {
    watch(groupedSensorTypes, (newSensorTypes) => {
      if (newSensorTypes && newSensorTypes.length > 0) {
        initializeNavigation(newSensorTypes)
      } else {
        resetNavigation()
      }
    }, { immediate: true })
  }

  // ===== RETURN =====
  return {
    // State
    selectedSensorType,
    selectedZone,
    comparisonZones,
    showComparisonModal,

    // Computed
    hasComparisonZones,
    availableZones,

    // Methods
    initializeNavigation,
    setSensorType,
    setZone,
    addComparisonZone,
    removeComparisonZone,
    clearComparisonZones,
    goToPreviousZone,
    goToNextZone,
    openComparisonModal,
    closeComparisonModal,
    resetNavigation,

    // Watchers
    watchCharts
  }
}