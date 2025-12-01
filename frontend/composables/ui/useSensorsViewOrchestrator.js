// composables/ui/useSensorsViewOrchestrator.js
import { computed, watch } from 'vue'
import { useAuthStore } from '../../stores/auth'

// Composables internos (privados)
import { useSensorData } from '../data/useSensorData'
import { useMobileChartNavigation } from './useMobileChartNavigation'
import { useSensorChart } from './useSensorChart'
import { useSensorFilter } from './useSensorFilter'

/**
 * Orquestador principal de la vista de sensores
 * ✅ Adaptado a arquitectura sin store de sensores
 */
export function useSensorsViewOrchestrator() {
  // ===== COMPOSABLES INTERNOS =====
  const authStore = useAuthStore()
  const sensorData = useSensorData()
  const sensorFilter = useSensorFilter()
  const chart = useSensorChart()
  const mobileNavigation = useMobileChartNavigation()

  // ===== ESTADO PÚBLICO =====
  const state = computed(() => ({
    // Loading y errores
    loading: sensorData.loading.value,
    error: sensorData.error.value,
    errorType: deriveErrorType(sensorData.error.value),
    errorMessage: deriveErrorMessage(sensorData.error.value),

    // Charts
    charts: sensorFilter.displayCharts.value,
    chartsReady: chart.chartsReady.value,

    // Navegación
    canSelectDates: sensorData.canSelectDates.value,
    selectedDateRange: sensorData.selectedDateRange.value,
    activeDay: sensorData.activeDay.value,
    activeWeek: sensorData.activeWeek.value,
    activeMonth: sensorData.activeMonth.value,
    isCustomPeriod: sensorData.isCustomPeriod.value,
    displayPremium: sensorData.displayPremium.value,

    // Staff
    isStaff: authStore.isStaff,
    showFullData: sensorData.showFullData.value,
    isLoadingFullData: sensorData.isLoadingFullData.value,

    // Filtros
    showFilter: sensorFilter.showFilter.value,
    sensorTypeOptions: sensorFilter.sensorTypeOptions.value,
    selectedTypesMap: sensorFilter.selectedTypesMap.value,

    // Navegación móvil
    selectedSensorType: mobileNavigation.selectedSensorType.value,
    selectedZone: mobileNavigation.selectedZone.value,
    comparisonZones: mobileNavigation.comparisonZones.value
  }))

  // ===== ACTIONS PÚBLICAS =====
  const actions = {
    handleDateChange: (dates) => {
      // Date range changed
    },

    handlePeriodChange: (period) => {
      sensorData.loadSensorData(period)
    },

    handleCustomDateChange: (dateRange) => {
      sensorData.loadCustomDateRange(dateRange)
    },

    handleFilterClick: () => {
      sensorFilter.openFilter()
    },

    handleFullDataToggle: (value) => {
      sensorData.toggleFullData(value)
    },

    handleApplyFilter: () => {
      sensorFilter.applyFilter()
      chart.optimizeChartsForMobile()
    },

    handleCloseFilter: () => {
      sensorFilter.closeFilter()
    },

    handleUpdateSelectedTypes: (value) => {
      sensorFilter.selectedTypesMap.value = value
    },

    handleRetry: () => {
      sensorData.retryLoad()
    },

    // Navegación móvil
    handleSensorTypeChange: (sensorType) => {
      mobileNavigation.setSensorType(sensorType, getGroupedSensorTypes())
    },

    handleZoneChange: (zone) => {
      mobileNavigation.setZone(zone)
    },

    handleAddComparisonZone: (zone) => {
      mobileNavigation.addComparisonZone(zone)
    },

    handleRemoveComparisonZone: (zone) => {
      mobileNavigation.removeComparisonZone(zone)
    },

    handleOpenComparisonModal: () => {
      // Obtener zonas disponibles para el sensor actual
      const groupedTypes = getGroupedSensorTypes()
      const currentSensorType = groupedTypes.find(st => st.code === mobileNavigation.selectedSensorType.value)
      
      let availableZones = []
      if (currentSensorType) {
        // Para humidity, contar zonas únicas (invernaderos)
        if (currentSensorType.code === 'humidity') {
          const zoneGroups = {}
          currentSensorType.charts.forEach(chart => {
            chart.series.forEach(series => {
              const zoneMatch = series.name.match(/(?:10cm|30cm)\s+(.+)/i)
              const zoneName = zoneMatch ? zoneMatch[1].trim() : series.name
              zoneGroups[zoneName] = true
            })
          })
          availableZones = Object.keys(zoneGroups)
        } else {
          // Para otros tipos, cada serie representa una zona
          availableZones = currentSensorType.charts.flatMap(chart => 
            chart.series.map(s => s.name)
          )
        }
      }
      
      return mobileNavigation.openComparisonModal(availableZones)
    }
  }

  // ===== LIFECYCLE =====
  const initialize = () => {
    // Setup DOM
    const appElement = document.getElementById('app')
    if (appElement?.style.paddingBottom) {
      appElement.style.paddingBottom = ''
    }

    const bodyElement = document.body
    if (bodyElement) {
      bodyElement.dataset.originalPadding = bodyElement.style.paddingBottom || ''
      bodyElement.style.paddingBottom = '0px'
    }

    // Setup watchers
    setupWatchers()

    // Initialize charts
    const cleanup = chart.initializeChartOptimizations()

    // Auto-load data on first mount
    if (!sensorData.hasAutoLoaded.value) {
      sensorData.loadSensorData(2) // 7 días por defecto
      sensorData.hasAutoLoaded.value = true
    }

    return cleanup
  }

  const cleanup = () => {
    const bodyElement = document.body
    if (bodyElement?.dataset.originalPadding !== undefined) {
      bodyElement.style.paddingBottom = bodyElement.dataset.originalPadding
      delete bodyElement.dataset.originalPadding
    }
  }

  const setupWatchers = () => {
    // ✅ Sincronizar chartsReady cuando cambien los charts
    watch(() => sensorData.charts.value, (newCharts) => {
      if (Array.isArray(newCharts) && newCharts.length > 0) {
        chart.setChartsReady(true)

        // Actualizar measures para filtros
        sensorData.measures.value = newCharts.map(c => ({
          code: c.code,
          name: c.name || c.code,
          series: c.series || []
        }))

        sensorFilter.setAllCharts(newCharts)
      } else {
        chart.clearCharts()
      }
    }, { deep: true })

    // Setup filter watchers
    sensorFilter.watchMeasures(sensorData.measures)
    sensorFilter.watchCharts(sensorData.charts)

    // Setup mobile navigation watchers
    const groupedSensorTypes = computed(() => getGroupedSensorTypes())
    mobileNavigation.watchCharts(groupedSensorTypes)
  }

  // ===== HELPERS PRIVADOS =====
  function deriveErrorType(error) {
    if (!error) return null
    if (error.code === 'NETWORK_ERROR') return 'network'
    if (error.code === 'NO_DATA') return 'empty'
    if (error.code === 'UNAUTHORIZED') return 'auth'
    return 'unknown'
  }

  function deriveErrorMessage(error) {
    return error?.message || 'Intenta cambiar el rango de fechas o actualizar.'
  }

  function getGroupedSensorTypes() {
    const charts = sensorFilter.displayCharts.value
    if (!Array.isArray(charts)) return []

    // Agrupar charts por code único
    const grouped = {}
    charts.forEach(chart => {
      if (!grouped[chart.code]) {
        grouped[chart.code] = {
          code: chart.code,
          name: chart.name,
          unit: chart.unit,
          color: chart.color,
          charts: [] // Todos los charts de este tipo
        }
      }
      grouped[chart.code].charts.push(chart)
    })
    return Object.values(grouped)
  }

  // ===== RETURN =====
  return {
    state,
    actions,
    initialize,
    cleanup
  }
}