<!-- frontend/components/charts/specialized/NutrientGauge.vue -->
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
import { computed } from 'vue'
import BaseChart from '../base/BaseChart.vue'
import { NutrientesGauge } from '@/charts/config/nutrientConfig'

/**
 * Wrapper para Gauge de Eficiencia de Nutrientes
 * ✅ Usa configuración de nutrientConfig.js
 * ✅ Mantiene colores y estilos originales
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
  
  width: {
    type: String,
    default: '100%'
  },
  
  height: {
    type: String,
    default: '300px'
  },
  
  loading: {
    type: Boolean,
    default: false
  }
})

defineEmits(['chart-ready'])

// ===== COMPUTED =====
const chartOptions = computed(() => {
  const gauge = new NutrientesGauge(props.value)
  return gauge.options
})
</script>

