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
import { Comparative } from '../config/generalConfig'
import BaseChart from './BaseChart.vue'

/**
 * Wrapper para Comparative (comparación entre grupos)
 * ✅ Usa configuración de generalConfig.js
 * ✅ Mantiene funcionalidad de thresholds (min/max)
 * ✅ Soporta múltiples series con colores personalizados
 * ✅ Añade exportación a Excel
 */

const props = defineProps({
  /**
   * Datos del chart comparativo
   * @example { name: 'Comparativa', series: [...], color: ['#5470c6', '#91cc75'] }
   */
  chartData: {
    type: Object,
    required: true,
    validator: (data) => {
      return data.name && data.series && Array.isArray(data.series)
    }
  },
  
  /**
   * Grupo del chart
   */
  group: {
    type: String,
    default: 'group'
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

const emit = defineEmits(['chart-ready', 'chart-click'])

// ===== STATE =====
const comparativeInstance = ref(null)
const { exportChartToExcel } = useChartExcelExport()

// ===== COMPUTED =====
const chartOptions = computed(() => {
  comparativeInstance.value = new Comparative(props.chartData, props.group)
  return comparativeInstance.value.options
})

// ===== METHODS =====
const handleChartReady = (chartInstance) => {
  emit('chart-ready', {
    chartInstance,
    comparative: comparativeInstance.value
  })
}

/**
 * Maneja el evento de exportación a Excel desde el toolbox
 */
const handleExportExcel = (event) => {
  const { chartData, chartTitle, chartCode } = event.detail
  const filename = `${chartCode || 'comparative'}-${new Date().toISOString().split('T')[0]}`
  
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
  getComparative: () => comparativeInstance.value
})
</script>