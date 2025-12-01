<!-- frontend/components/charts/specialized/SoilGauge.vue -->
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
import { SueloGauge } from '@/charts/config/soilConfig'

/**
 * Wrapper para Gauge de Humedad del Suelo
 * ✅ Usa configuración de soilConfig.js
 * ✅ Acepta colores personalizados por rango
 */

const props = defineProps({
  /**
   * Valor de humedad (6-36%)
   */
  value: {
    type: Number,
    required: true,
    validator: (v) => v >= 6 && v <= 36
  },
  
  /**
   * Array de colores por rango [[value1, color1], [value2, color2], ...]
   */
  colors: {
    type: Array,
    required: true,
    validator: (arr) => arr.every(([val, color]) => 
      typeof val === 'number' && typeof color === 'string'
    )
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
  const gauge = new SueloGauge(props.colors, props.value)
  return gauge.options
})
</script>