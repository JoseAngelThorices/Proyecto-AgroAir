<!-- ========================================== -->
<!-- NutrientBarChart.vue -->
<!-- ========================================== -->

<template>
  <BaseChart 
    :options="chartOptions" 
    :height="height"
    :width="width"
    :loading="loading"
  />
</template>

<script setup>
import { computed } from 'vue'
import BaseChart from '../base/BaseChart.vue'
import { NutrientesBar } from '@/charts/config/nutrientConfig'

/**
 * Wrapper para gráfico de barras de nutrientes (N Perdido vs N Riego)
 */

const props = defineProps({
  /**
   * Nitrógeno perdido (kg/ha)
   */
  nPerdido: {
    type: Number,
    required: true
  },
  
  /**
   * Nitrógeno de riego (kg/ha)
   */
  nRiego: {
    type: Number,
    required: true
  },
  
  width: {
    type: String,
    default: '100%'
  },
  
  height: {
    type: String,
    default: '400px'
  },
  
  loading: {
    type: Boolean,
    default: false
  }
})

const chartOptions = computed(() => {
  const bar = new NutrientesBar(props.nPerdido, props.nRiego)
  return bar.options
})
</script>