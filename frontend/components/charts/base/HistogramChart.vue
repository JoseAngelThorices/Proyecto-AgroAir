<!-- frontend/components/charts/specialized/HistogramChart.vue -->
<template>
  <BaseChart 
    :options="chartOptions" 
    :height="height"
    :width="width"
    :loading="loading"
    @chart-ready="handleChartReady"
    @chart-click="$emit('chart-click', $event)"
  />
</template>

<script setup>
import { useChartExcelExport } from '@/composables/useChartExcelExport'
import { computed, onMounted, onUnmounted, ref } from 'vue'
import BaseChart from '../base/BaseChart.vue'
import { Histogram } from '../config/generalConfig'

/**
 * Wrapper para Histogram (evolutivo de sensores)
 * ✅ Usa configuración de generalConfig.js
 * ✅ Mantiene toda la funcionalidad original (magicType, dataZoom, etc.)
 * ✅ Soporta actualización de series en tiempo real
 * ✅ Añade exportación a Excel
 */

const props = defineProps({
  /**
   * Datos del chart en formato backend
   * @example { name: 'Temperatura', code: 'temp', unit: '°C', series: [...] }
   */
  chartData: {
    type: Object,
    required: true,
    validator: (data) => {
      return data.name && data.series && Array.isArray(data.series)
    }
  },
  
  /**
   * Grupo del chart (para filtrado)
   */
  group: {
    type: String,
    default: 'sensors'
  },
  
  /**
   * Si es versión desktop (para aplicar lógica de selección por defecto)
   */
  isDesktop: {
    type: Boolean,
    default: false
  },
  
  width: {
    type: String,
    default: '100%'
  },
  
  height: {
    type: String,
    default: '500px'
  },
  
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['chart-ready', 'chart-click', 'series-updated'])

// ===== STATE =====
const histogramInstance = ref(null)
const { exportChartToExcel } = useChartExcelExport()

// ===== COMPUTED =====
const chartOptions = computed(() => {
  histogramInstance.value = new Histogram(props.chartData, props.group, props.isDesktop)
  return histogramInstance.value.options
})

// ===== METHODS =====
const handleChartReady = (chartInstance) => {
  emit('chart-ready', {
    chartInstance,
    histogram: histogramInstance.value
  })
}

/**
 * Método público para actualizar series (usado en tiempo real)
 * @param {Array} newSeries - Nuevas series a añadir
 */
const updateSeries = (newSeries) => {
  if (histogramInstance.value) {
    histogramInstance.value.updateSeries(newSeries)
    emit('series-updated', newSeries)
  }
}

/**
 * Maneja el evento de exportación a Excel desde el toolbox
 */
const handleExportExcel = (event) => {
  const { chartData, chartTitle, chartCode } = event.detail
  const filename = `${chartCode || 'chart'}-${new Date().toISOString().split('T')[0]}`
  
  exportChartToExcel({
    chartData,
    filename
  })
}

// ===== LIFECYCLE =====
onMounted(() => {
  // Escuchar evento personalizado de exportación
  window.addEventListener('chart-export-excel', handleExportExcel)
})

onUnmounted(() => {
  window.removeEventListener('chart-export-excel', handleExportExcel)
})

// ===== EXPOSE =====
defineExpose({
  updateSeries,
  getHistogram: () => histogramInstance.value
})
</script>