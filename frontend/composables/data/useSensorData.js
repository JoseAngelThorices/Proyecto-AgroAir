// composables/data/useSensorData.js
import dayjs from 'dayjs'
import { computed, ref } from 'vue'
import DataService from '../../services/sensor/sensorService'
import { useAuthStore } from '../../stores/auth'
import { useFarmlandsStore } from '../../stores/farmlands'
import { useSensorAnalytics } from '../business/useSensorAnalytics'

export function useSensorData() {
  // ===== DEPENDENCIAS EXTERNAS =====
  const authStore = useAuthStore()
  const farmlandsStore = useFarmlandsStore()

  // Composables especializados
  const { processSensorData } = useSensorAnalytics()

  // ===== STATE LOCAL (refs) - NO Pinia =====
  const charts = ref([])
  const measures = ref([])
  const loading = ref(false)
  const error = ref(false)
  const showFullData = ref(false)
  const isLoadingFullData = ref(false)
  const lastRequestParams = ref(null)
  const hasAutoLoaded = ref(false)
  const isRequestInProgress = ref(false)
  const canSelectDates = ref(false)
  const selectedDateRange = ref([])
  const currentTimePeriod = ref(null)

  // ===== COMPUTED =====
  const farmland = computed(() => farmlandsStore.selectedFarmland)
  const nodes = computed(() => farmlandsStore.nodes)

  const displayPremium = computed(() => {
    if (farmland.value && farmland.value.premium !== undefined && !farmland.value.premium) {
      return 'none'
    }
    return 'initial'
  })

  const loadingState = computed(() => {
    const initialPending = !hasAutoLoaded.value && (!charts.value || charts.value.length === 0)
    return loading.value || initialPending
  })

  const activeDay = computed(() => currentTimePeriod.value === 'day')
  const activeWeek = computed(() => currentTimePeriod.value === 'week')
  const activeMonth = computed(() => currentTimePeriod.value === 'month')
  const isCustomPeriod = computed(() => currentTimePeriod.value === 'custom')

  // ===== METHODS =====

  /**
   * Carga datos de sensores para un período específico
   */
  const loadSensorData = async (period) => {
    if (!farmland.value) return

    // Actualizar período
    currentTimePeriod.value = period === 1 ? 'day' : period === 2 ? 'week' : 'month'

    // Calcular rango de fechas
    const { fromDate, toDate } = calculateDateRange(period)
    selectedDateRange.value = [dayjs.unix(fromDate).toDate(), dayjs.unix(toDate).toDate()]

    // Deshabilitar selección personalizada de fechas
    canSelectDates.value = false

    // Cargar datos
    const useFull = authStore.isStaff && showFullData.value
    await requestDataWithMode(selectedDateRange.value, useFull)
  }

  /**
   * Carga datos de sensores con rango de fechas personalizado
   */
  const loadCustomDateRange = async (dateRange) => {
    if (!farmland.value || !dateRange || dateRange.length !== 2) return

    // Habilitar modo de selección personalizada
    canSelectDates.value = true
    currentTimePeriod.value = 'custom'

    // Actualizar rango seleccionado
    selectedDateRange.value = dateRange

    // Cargar datos
    const useFull = authStore.isStaff && showFullData.value
    await requestDataWithMode(selectedDateRange.value, useFull)
  }

  /**
   * Calcula el rango de fechas según el período
   */
  const calculateDateRange = (period) => {
    const toDate = dayjs().startOf('day').unix() + 86400
    let fromDate

    if (period === 1) fromDate = toDate - 86400 // 24 horas
    else if (period === 2) fromDate = toDate - 604800 // 7 días
    else if (period === 3 && farmland.value?.premium) fromDate = toDate - 2629743 // 30 días

    return { fromDate, toDate }
  }

  /**
   * Hace petición de datos según el modo (full o normal)
   */
  const requestDataWithMode = async (dates, useFull = false) => {
    if (!farmland.value || !dates?.length) return
    if (!nodes.value?.length) return
    if (isRequestInProgress.value) return

    isRequestInProgress.value = true
    loading.value = true
    error.value = false

    try {
      const { data_post } = prepareRequestData(dates)

      lastRequestParams.value = {
        farmlandCode: farmland.value.code,
        data_post
      }

      const serviceMethod = useFull
        ? DataService.requestSensorDataFull
        : DataService.requestSensorData

      const response = await serviceMethod(farmland.value.code, data_post)

      if (response.data.measures?.length === 0) {
        charts.value = []
        measures.value = []
      } else {
        // ✅ Llamada pura - recibir resultado y asignar
        const { measures: newMeasures, chartConfigs: newChartConfigs } = processSensorData(response.data)
        measures.value = newMeasures
        charts.value = newChartConfigs
      }
    } catch (err) {
      console.error('❌ Error loading sensor data:', err)
      error.value = true
      charts.value = []
    } finally {
      loading.value = false
      isRequestInProgress.value = false
    }
  }

  /**
   * Prepara los datos para la petición
   */
  const prepareRequestData = (dates) => {
    const from_date = dayjs(dates[0]).unix()
    const to_date = dayjs(dates[1]).unix()

    const nodes_post = []
    if (nodes.value?.length > 0) {
      nodes.value.forEach((node) => {
        const sensors = node.sensors.map((sensor) => sensor.id)
        nodes_post.push({
          id: node.code,
          sensors,
          from_date,
          to_date
        })
      })
    }

    return {
      from_date,
      to_date,
      data_post: { nodes: nodes_post }
    }
  }

  /**
   * Toggle entre datos completos y filtrados
   */
  const toggleFullData = async (value) => {
    if (!lastRequestParams.value) return

    isLoadingFullData.value = true

    try {
      const { farmlandCode, data_post } = lastRequestParams.value
      const serviceMethod = value
        ? DataService.requestSensorDataFull
        : DataService.requestSensorData

      const response = await serviceMethod(farmlandCode, data_post)

      if (response.data.measures?.length === 0) {
        charts.value = []
        measures.value = []
      } else {
        // ✅ Llamada pura
        const { measures: newMeasures, chartConfigs: newChartConfigs } = processSensorData(response.data)
        measures.value = newMeasures
        charts.value = newChartConfigs
      }

      showFullData.value = value

      // Delay mínimo para animación
      await new Promise(resolve => setTimeout(resolve, 300))

    } catch (error) {
      console.error('Error toggling full data:', error)
    } finally {
      isLoadingFullData.value = false
    }
  }

  /**
   * Reintenta cargar datos usando el último período
   */
  const retryLoad = () => {
    if (currentTimePeriod.value) {
      const periodMap = { 'day': 1, 'week': 2, 'month': 3 }
      loadSensorData(periodMap[currentTimePeriod.value])
    } else {
      loadSensorData(2) // Por defecto 7 días
    }
  }

  // ===== RETURN =====
  return {
    // State
    charts,
    measures,
    loading: loadingState,
    error,
    showFullData,
    isLoadingFullData,
    currentTimePeriod,
    selectedDateRange,
    canSelectDates,
    hasAutoLoaded,

    // Computed
    activeDay,
    activeWeek,
    activeMonth,
    isCustomPeriod,
    displayPremium,

    // Methods
    loadSensorData,
    loadCustomDateRange,
    toggleFullData,
    retryLoad
  }
}