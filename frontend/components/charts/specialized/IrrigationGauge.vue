<!-- frontend/components/charts/specialized/IrrigationGauge.vue -->
<template>
  <BaseChart 
    :options="chartOptions" 
    :height="height"
    :width="width"
    :loading="loading"
    @chart-ready="$emit('chart-ready', $event)"
  />
</template>

<script setup>
import { RiegoGauge } from '@/components/charts/config/irrigationConfig'
import { computed } from 'vue'
import BaseChart from '../base/BaseChart.vue'

/**
 * Wrapper para Gauge de Eficiencia de Riego
 * ✅ Usa configuración de irrigationConfig.js
 * ✅ Mantiene estilos originales
 */

const props = defineProps({
  /**
   * Valor de eficiencia (0-100)
   */
  value: {
    type: Number,
    required: true,
    validator: (v) => v >= 0 && v <= 100
  },
  
  /**
   * Overrides de configuración (opcional)
   */
  overrides: {
    type: Object,
    default: () => ({})
  },
  
  width: {
    type: String,
    default: '100%'
  },
  
  height: {
    type: String,
    default: '200px'
  },
  
  loading: {
    type: Boolean,
    default: false
  }
})

defineEmits(['chart-ready'])

// ===== COMPUTED =====
const chartOptions = computed(() => {
  const gauge = new RiegoGauge(props.value, props.overrides)
  return gauge.options
})
</script>
