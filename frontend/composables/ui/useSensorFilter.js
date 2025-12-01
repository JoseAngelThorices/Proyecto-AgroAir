// composables/ui/useSensorFilter.js
import { computed, ref, watch } from 'vue'

/**
 * Composable para gestión de filtros de sensores
 * ✅ Estado único + snapshot para cancelación
 */
export function useSensorFilter() {
  // ===== STATE =====
  const showFilter = ref(false)
  const sensorTypeOptions = ref([])
  const selectedTypesMap = ref({}) // ✅ Un solo estado
  const snapshotBeforeEdit = ref(null) // ✅ Snapshot para cancelar
  const filteredCharts = ref(null)
  const allCharts = ref([])

  // ===== COMPUTED =====

  /**
   * Gráficos a mostrar (filtrados o todos)
   */
  const displayCharts = computed(() => {
    return filteredCharts.value !== null ? filteredCharts.value : allCharts.value
  })

  // ===== METHODS =====

  /**
   * Abre el modal de filtros
   */
  const openFilter = () => {
    // ✅ Guardar snapshot para poder cancelar
    snapshotBeforeEdit.value = { ...selectedTypesMap.value }

    // Inicializar si está vacío
    if (Object.keys(selectedTypesMap.value).length === 0) {
      const defaultSelection = {}
      sensorTypeOptions.value.forEach(opt => {
        defaultSelection[opt.value] = true
      })
      selectedTypesMap.value = defaultSelection
      snapshotBeforeEdit.value = { ...defaultSelection }
    }

    showFilter.value = true
  }

  /**
   * Cierra el modal de filtros (descarta cambios pendientes)
   */
  const closeFilter = () => {
    // ✅ Restaurar snapshot (cancelar cambios)
    if (snapshotBeforeEdit.value) {
      selectedTypesMap.value = { ...snapshotBeforeEdit.value }
    }
    showFilter.value = false
  }

  /**
   * Aplica el filtro (confirmar cambios)
   */
  const applyFilter = () => {
    // ✅ Confirmar cambios (ya aplicados por preview)
    snapshotBeforeEdit.value = null
    showFilter.value = false
  }

  /**
   * Actualiza las opciones de filtro basadas en las measures
   */
  const updateFilterOptions = (measures) => {
    const sensorTypesMap = new Map()

    if (measures && Array.isArray(measures)) {
      measures.forEach(measure => {
        if (measure?.code && measure?.name) {
          sensorTypesMap.set(String(measure.code), String(measure.name))
        }
      })
    }

    // Convertir Map a array ordenado
    sensorTypeOptions.value = Array.from(sensorTypesMap.entries())
      .map(([code, name]) => ({ value: code, label: name }))
      .sort((a, b) => a.label.localeCompare(b.label))
  }

  /**
   * Aplica el filtro actual (para preview en tiempo real)
   */
  const applyCurrentFilter = () => {
    const activeTypes = Object.entries(selectedTypesMap.value)
      .filter(([, isActive]) => isActive)
      .map(([sensorType]) => sensorType)

    const charts = allCharts.value

    if (!Array.isArray(charts) || charts.length === 0) {
      filteredCharts.value = null
      return
    }

    // Si todos están seleccionados o ninguno, mostrar todos
    const allAvailableTypes = sensorTypeOptions.value.map(opt => opt.value)
    const allSelected = allAvailableTypes.every(type => selectedTypesMap.value[type])

    if (activeTypes.length === 0 || allSelected) {
      filteredCharts.value = null
      return
    }

    // Filtrar charts por tipos activos
    filteredCharts.value = charts
      .filter(chart => chart.code && activeTypes.includes(chart.code))
  }

  /**
   * Resetea el filtro
   */
  const resetFilter = () => {
    selectedTypesMap.value = {}
    filteredCharts.value = null
  }

  /**
   * Actualiza la referencia a todos los gráficos
   */
  const setAllCharts = (charts) => {
    allCharts.value = Array.isArray(charts) ? charts : []
  }

  // ===== WATCHERS =====

  /**
   * Actualiza opciones cuando cambian las measures
   */
  const watchMeasures = (measures) => {
    watch(measures, (newMeasures) => {
      if (newMeasures && Array.isArray(newMeasures)) {
        updateFilterOptions(newMeasures)

        // Ajustar filtro aplicado si cambian las measures
        const hasAppliedFilter = Object.keys(selectedTypesMap.value).length > 0
        if (hasAppliedFilter) {
          const availableSensorCodes = sensorTypeOptions.value.map(opt => opt.value)
          const adjustedFilter = {}

          availableSensorCodes.forEach(sensorCode => {
            adjustedFilter[sensorCode] = selectedTypesMap.value[sensorCode] ?? true
          })

          selectedTypesMap.value = adjustedFilter
        }
      }
    }, { immediate: true, deep: true })
  }

  /**
   * Re-aplica filtro cuando cambian los charts
   */
  const watchCharts = (charts) => {
    watch(charts, (newCharts) => {
      if (Array.isArray(newCharts) && newCharts.length > 0) {
        setAllCharts(newCharts)

        const hasAppliedFilter = Object.keys(selectedTypesMap.value).length > 0
        if (hasAppliedFilter) {
          applyCurrentFilter()
        }
      }
    }, { deep: true })
  }

  /**
   * Preview en tiempo real cuando cambia la selección (solo si modal abierto)
   */
  watch(selectedTypesMap, () => {
    if (showFilter.value) {
      applyCurrentFilter()
    }
  }, { deep: true })

  // ===== RETURN =====
  return {
    // State
    showFilter,
    sensorTypeOptions,
    selectedTypesMap,
    filteredCharts,

    // Computed
    displayCharts,

    // Methods
    openFilter,
    closeFilter,
    applyFilter,
    resetFilter,
    setAllCharts,
    updateFilterOptions,

    // Watchers
    watchMeasures,
    watchCharts
  }
}