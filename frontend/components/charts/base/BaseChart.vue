<!-- frontend/components/charts/base/BaseChart.vue -->
<template>
  <div 
    ref="chartRef" 
    :style="{ width: width, height: height }"
    class="base-chart"
  />
</template>

<script setup>
import * as echarts from 'echarts'
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

/**
 * Wrapper base para ECharts - Reutilizable para todos los tipos de gráficos
 * ✅ Responsabilidad ÚNICA: renderizar y gestionar instancia ECharts
 * ✅ Props genéricas - acepta cualquier configuración ECharts
 * ✅ Gestiona lifecycle y resize automático
 */

const props = defineProps({
  /**
   * Opciones de configuración ECharts (objeto options completo)
   */
  options: {
    type: Object,
    required: true
  },
  
  /**
   * Ancho del chart (CSS)
   */
  width: {
    type: String,
    default: '100%'
  },
  
  /**
   * Alto del chart (CSS)
   */
  height: {
    type: String,
    default: '400px'
  },
  
  /**
   * Tema ECharts (opcional)
   */
  theme: {
    type: String,
    default: null
  },
  
  /**
   * Loading state
   */
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['chart-ready', 'chart-click', 'chart-error'])

// ===== STATE =====
const chartRef = ref(null)
let chartInstance = null
let resizeObserver = null

// ===== LIFECYCLE =====
onMounted(() => {
  initChart()
})

onBeforeUnmount(() => {
  destroyChart()
})

// ===== WATCHERS =====
watch(() => props.options, (newOptions) => {
  if (chartInstance && newOptions) {
    updateChart(newOptions)
  }
}, { deep: true })

watch(() => props.loading, (isLoading) => {
  if (!chartInstance) return
  
  if (isLoading) {
    chartInstance.showLoading()
  } else {
    chartInstance.hideLoading()
  }
})

// ===== METHODS =====

/**
 * Inicializa la instancia de ECharts
 */
const initChart = async () => {
  if (!chartRef.value) return
  
  try {
    // Crear instancia
    chartInstance = echarts.init(chartRef.value, props.theme)
    
    // Configurar opciones
    chartInstance.setOption(props.options)
    
    // Setup eventos
    setupEvents()
    
    // Setup resize observer
    setupResizeObserver()
    
    // Emit ready
    emit('chart-ready', chartInstance)
    
  } catch (error) {
    console.error('Error initializing chart:', error)
    emit('chart-error', error)
  }
}

/**
 * Actualiza las opciones del chart
 */
const updateChart = (newOptions) => {
  if (!chartInstance) return
  
  try {
    chartInstance.setOption(newOptions, true)
  } catch (error) {
    console.error('Error updating chart:', error)
    emit('chart-error', error)
  }
}

/**
 * Setup event listeners
 */
const setupEvents = () => {
  if (!chartInstance) return
  
  chartInstance.on('click', (params) => {
    emit('chart-click', params)
  })
}

/**
 * Setup resize observer para responsive
 */
const setupResizeObserver = () => {
  if (!chartRef.value || !chartInstance) return
  
  resizeObserver = new ResizeObserver(() => {
    chartInstance?.resize()
  })
  
  resizeObserver.observe(chartRef.value)
}

/**
 * Destruye el chart y limpia recursos
 */
const destroyChart = () => {
  if (resizeObserver) {
    resizeObserver.disconnect()
    resizeObserver = null
  }
  
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
}

/**
 * Exponer método público para resize manual
 */
const resize = () => {
  chartInstance?.resize()
}

/**
 * Exponer instancia del chart (para casos avanzados)
 */
const getChartInstance = () => chartInstance

// ===== EXPOSE =====
defineExpose({
  resize,
  getChartInstance
})
</script>

<style scoped lang="scss">
.base-chart {
  width: 100%;
  height: 100%;
  min-height: 200px;
  transition: all 0.3s ease;
}
</style>