// filepath: frontend/composables/legacy/useBaseChart.js

/**
 * @deprecated Este composable es LEGACY y será eliminado.
 * 
 * ⚠️ NO USAR EN CÓDIGO NUEVO ⚠️
 * 
 * Este composable importa componentes directamente, lo cual rompe
 * la arquitectura limpia. Usar el sistema de charts refactorizado:
 * 
 * - BaseChart.vue (wrapper genérico para ECharts)
 * - HistogramChart.vue (para gráficos evolutivos de sensores)
 * - Configs en components/charts/config/ (generalConfig.js, etc.)
 * 
 * Este composable se eliminará cuando ClimatePage y GroupsPage
 * se refactoricen según el nuevo patrón de arquitectura.
 * 
 * Última actualización: 13 de noviembre de 2025
 */

import dayjs from 'dayjs'
import utc from 'dayjs/plugin/utc'
import * as echarts from 'echarts'
import { computed, nextTick, onBeforeMount, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { Comparative, Histogram } from '../../components/charts'
import settings from '../../globals'
import DataService from '../../services/data'
import { useFarmlandsStore } from '../../stores/farmlands'

dayjs.extend(utc)

const COMPARATIVE = 1
const EVOLUTION = 2

/**
 * Composable para la funcionalidad base de páginas de gráficos
 * Reemplaza la herencia de BaseChartPage con lógica reutilizable
 * 
 * @deprecated Ver comentario superior
 */
export function useBaseChart() {
  // Store y router
  const route = useRoute()
  const farmlandsStore = useFarmlandsStore()

  // Computed properties del store
  const farmland = computed(() => farmlandsStore.selectedFarmland)
  const nodes = computed(() => farmlandsStore.nodes)

  // State reactivo
  const state = reactive({
    data: [],
    day: new Date(1997, 9, 3),
    oneDay: 24 * 3600 * 1000,
    value: 10,
    charts: [],
    chartsReady: false, // Flag para controlar cuando los gráficos están listos
    groupName: 'group',
    connected: true,
    loading: false,
    initialNode: null,
    noRequest: true,
    tableData: [],
    tableSensors: [],
    tableOrderBy: {
      prop: '',
      order: 'descending' // newest on top
    },
    sidebarOpen: true,
    active_day: '',
    active_week: 'true',
    active_month: '',
    display_premium: 'initial',
    selectedDateRange: []
  })

  // Ref para sidebar
  const sidebarRef = ref(null)

  // Watch para conectar/desconectar gráficos
  watch(
    () => state.connected,
    (value) => {
      echarts[value ? 'connect' : 'disconnect'](state.groupName)
    },
    { immediate: true }
  )

  /**
   * Inicialización antes del montaje
   */
  const beforeMountBase = () => {
    try {
      if (route && route.params && route.params.node) {
        state.initialNode = route.params.node
      }
      if (farmland.value && farmland.value.premium !== undefined && !farmland.value.premium) {
        state.display_premium = 'none'
      }
    } catch (error) {
      state.display_premium = 'initial'
    }
  }

  // Hook de ciclo de vida
  onBeforeMount(() => {
    nextTick(() => {
      beforeMountBase()
    })
  })

  /**
   * Genera referencia de gráfico
   */
  const chartRef = (index) => {
    return 'chart' + index
  }

  /**
   * Solicitud de actualización en tiempo real
   */
  const requestRealTimeUpdate = (requestNodes) => {
    headerbar(2)
  }

  /**
   * Solicitud de evolución
   */
  const requestEvolution = (requestNodes) => {
    headerbar(2)
  }

  /**
   * Solicitud comparativa
   */
  const requestComparative = (requestNodes) => {
    headerbar(2)
  }

  /**
   * Espera a que los contenedores de gráficos tengan dimensiones
   */
  const waitForContainers = () => {
    return new Promise((resolve) => {
      const checkDimensions = () => {
        // Buscar contenedores de gráficos en el DOM
        const containers = document.querySelectorAll('.chart-content, .sensor-chart')
        
        if (containers.length === 0) {
          // Si no hay contenedores aún, esperar un frame más
          requestAnimationFrame(checkDimensions)
          return
        }
        
        // Verificar que al menos un contenedor tenga dimensiones
        let hasValidContainer = false
        containers.forEach(container => {
          if (container.clientWidth > 0 && container.clientHeight > 0) {
            hasValidContainer = true
          }
        })
        
        if (hasValidContainer) {
          resolve()
        } else {
          // Esperar otro frame si las dimensiones son 0
          requestAnimationFrame(checkDimensions)
        }
      }
      
      // Iniciar la verificación
      checkDimensions()
    })
  }

  /**
   * Muestra los gráficos según el tipo
   */
  const showCharts = async (data, type) => {
    // Primero ocultar los gráficos existentes y limpiar
    state.chartsReady = false
    state.charts = []
    
    // Crear los objetos de gráficos
    const newCharts = []
    
    if (type === COMPARATIVE) {
      data.measures.forEach((chart) => {
        if (chart.showChart) {
          const newChart = new Comparative(chart, state.groupName)
          newCharts.push(newChart)
        }
      })
    } else if (type === EVOLUTION) {
      data.measures.forEach((chart) => {
        if (chart.showChart) {
          const newChart = new Histogram(chart, state.groupName)
          newCharts.push(newChart)
        }
      })
    }
    
    // Asignar los gráficos al estado
    state.charts = newCharts
    
    // Esperar a que Vue actualice el DOM
    await nextTick()
    
    // Esperar a que los contenedores tengan dimensiones válidas
    await waitForContainers()
    
    // Ahora sí, activar el renderizado
    state.chartsReady = true
  }

  /**
   * Actualiza series de gráficos existentes
   */
  const updateCharts = (data) => {
    data.measures.forEach((chart) => {
      if (chart.showChart) {
        const pageChart = state.charts.find((c) => c.code === chart.code)
        if (pageChart) pageChart.updateSeries(chart.series)
      }
    })
  }

  /**
   * Muestra tabla de datos
   */
  const showTable = (data, type, t) => {
    const tableObj = {}
    state.tableSensors = []

    if (type === COMPARATIVE) {
      const slotLabel = t ? t('Time slot') : 'Time slot'
      state.tableOrderBy.prop = slotLabel

      data.measures.forEach((chart) => {
        if (chart.showTable) {
          let serieDate = ''
          let serieValue = ''
          chart.series.forEach((serie) => {
            serieDate = serie.name + (t ? t(': Date') : ': Date')
            serieValue = serie.name + (t ? t(': Value') : ': Value')
            if (state.tableSensors.indexOf(serieDate) === -1) {
              state.tableSensors.push(serieDate)
            }
            if (state.tableSensors.indexOf(serieValue) === -1) {
              state.tableSensors.push(serieValue)
            }
            serie.data.forEach((e) => {
              if (typeof e.value[1] !== 'undefined' && e.value[1] !== null) {
                if (!tableObj.hasOwnProperty(e.value[0].toString())) {
                  tableObj[e.value[0].toString()] = {}
                }
                ;[
                  tableObj[e.value[0].toString()][slotLabel],
                  tableObj[e.value[0].toString()][serieValue]
                ] = e.value
                tableObj[e.value[0].toString()][serieDate] = dayjs
                  .utc(e.name * 1000)
                  .format(settings.TEXT_DATE_FORMAT)
              }
            })
          })
        }
      })
      state.tableData = Object.values(tableObj)
    } else if (type === EVOLUTION) {
      const dateLabel = t ? t('Date') : 'Date'
      state.tableSensors = [dateLabel]
      state.tableOrderBy.prop = dateLabel

      data.measures.forEach((chart) => {
        if (chart.showTable) {
          chart.series.forEach((serie) => {
            state.tableSensors.push(serie.name)
            serie.data.forEach((e) => {
              if (typeof e.value[1] !== 'undefined' && e.value[1] !== null) {
                if (!tableObj.hasOwnProperty(e.name.toString())) {
                  tableObj[e.name.toString()] = { timestamp: e.name }
                  tableObj[e.name.toString()][dateLabel] = dayjs
                    .utc(e.name * 1000)
                    .format(settings.TEXT_DATE_FORMAT)
                }
                ;[, tableObj[e.name.toString()][serie.name]] = e.value
              }
            })
          })
        }
      })
      state.tableData = Object.values(tableObj)
    }
  }

  /**
   * Actualiza tabla de datos
   */
  const updateTable = (data, t) => {
    const tableObj = {}
    state.tableData.forEach((d) => {
      tableObj[d.timestamp.toString()] = d
    })

    const dateLabel = t ? t('Date') : 'Date'
    data.measures.forEach((chart) => {
      if (chart.showTable) {
        chart.series.forEach((serie) => {
          serie.data.forEach((e) => {
            if (!tableObj.hasOwnProperty(e.name.toString())) {
              tableObj[e.name.toString()] = { timestamp: e.name }
              tableObj[e.name.toString()][dateLabel] = dayjs
                .utc(e.name * 1000)
                .format(settings.TEXT_DATE_FORMAT)
            }
            ;[, tableObj[e.name.toString()][serie.name]] = e.value
          })
        })
      }
    })
    state.tableData = Object.values(tableObj)
  }

  /**
   * Maneja la selección de período en la barra de navegación
   */
  const headerbar = (id) => {
    // Verificación defensiva para farmland
    if (!farmland.value) {
      return
    }

    let fromDate
    const toDate = dayjs().startOf('day').unix() + 86400

    if (id === 1) {
      state.active_day = 'true'
      state.active_week = ''
      state.active_month = ''
      fromDate = toDate - 86400
    } else if (id === 2) {
      state.active_day = ''
      state.active_week = 'true'
      state.active_month = ''
      fromDate = toDate - 604800
    } else if (id === 3 && farmland.value.premium) {
      state.active_day = ''
      state.active_week = ''
      state.active_month = 'true'
      fromDate = toDate - 2629743
    }

    state.selectedDateRange = [dayjs.unix(fromDate).toDate(), dayjs.unix(toDate).toDate()]

    requestDataByDateRange(state.selectedDateRange)
  }

  /**
   * Maneja cambio de fechas
   */
  const dateChange = (dates) => {
    requestDataByDateRange(dates)
  }

  /**
   * Solicita datos por rango de fechas
   */
  const requestDataByDateRange = (dates) => {
    // Verificaciones defensivas
    if (!farmland.value) {
      return
    }

    if (!nodes.value || !Array.isArray(nodes.value)) {
      return
    }

    const from_date = dayjs(dates[0]).unix()
    const to_date = dayjs(dates[1]).unix()

    const nodes_post = []
    nodes.value.forEach((node) => {
      const sensors = node.sensors.map((sensor) => sensor.id)
      nodes_post.push({
        id: node.code,
        sensors,
        from_date,
        to_date
      })
    })

    const data_post = { nodes: nodes_post }

    state.loading = true
    closeSidebar()
    state.noRequest = false

    DataService.requestSensorData(farmland.value.code, data_post)
      .then((response) => {
        if (response.data.measures.length === 0) {
          state.noRequest = false
          state.charts = []
          state.tableSensors = []
          state.tableData = []
        } else {
          // showCharts maneja el timing internamente con setTimeout
          showCharts(response.data, EVOLUTION)
          // showTable requiere función de traducción, se debe pasar desde el componente
          // showTable(response.data, EVOLUTION, t)
          state.noRequest = true
        }
        state.loading = false
      })
      .catch((error) => {
        state.loading = false
        state.noRequest = true
      })
  }

  /**
   * Cierra la barra lateral
   */
  const closeSidebar = () => {
    if (sidebarRef.value) {
      sidebarRef.value.setSidebar(false)
    }
  }

  /**
   * Abre la barra lateral
   */
  const openSidebar = () => {
    if (sidebarRef.value) {
      sidebarRef.value.setSidebar(true)
    }
  }

  /**
   * Computed property para determinar si no hay resultados
   */
  const noResults = computed(() => {
    return !state.loading && state.charts.length === 0
  })

  // Retornar todo lo necesario
  return {
    // State
    state,
    
    // Computed
    farmland,
    nodes,
    noResults,
    
    // Refs
    sidebarRef,
    
    // Methods
    chartRef,
    requestRealTimeUpdate,
    requestEvolution,
    requestComparative,
    showCharts,
    updateCharts,
    showTable,
    updateTable,
    headerbar,
    dateChange,
    requestDataByDateRange,
    closeSidebar,
    openSidebar,
    beforeMountBase,
    
    // Constants (para componentes que los necesiten)
    COMPARATIVE,
    EVOLUTION
  }
}

export default useBaseChart
