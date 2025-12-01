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
import { CultivoGauge } from '@/charts/config/cultivationConfig'

/**
 * Wrapper para Gauge de Cobertura Vegetal
 * ✅ Usa configuración de cultivationConfig.js
 */

const props = defineProps({
  /**
   * Valor de cobertura vegetal (0-100%)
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
  const gauge = new CultivoGauge(props.value)
  return gauge.options
})
</script>