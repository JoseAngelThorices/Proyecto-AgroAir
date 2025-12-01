
<!-- ========================================== -->
<!-- IrrigationBarChart.vue -->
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
import { RiegoBar, RiegoBar2 } from '@/components/charts/config/irrigationConfig'
import { computed } from 'vue'
import BaseChart from '../base/BaseChart.vue'

const props = defineProps({
  /**
   * Valor Cultivo (m3/ha)
   */
  cultivo: {
    type: Number,
    required: true
  },
  
  /**
   * Valor Recomendado (m3/ha)
   */
  recomendado: {
    type: Number,
    required: true
  },
  
  /**
   * Valor Riego (m3/ha)
   */
  riego: {
    type: Number,
    required: true
  },
  
  /**
   * Límite mensual (opcional)
   */
  limite: {
    type: Number,
    default: null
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
  // Usar RiegoBar2 si hay límite, sino RiegoBar
  const ChartClass = props.limite !== null ? RiegoBar2 : RiegoBar
  
  const bar = props.limite !== null
    ? new ChartClass(props.cultivo, props.recomendado, props.riego, props.limite)
    : new ChartClass(props.cultivo, props.recomendado, props.riego)
  
  return bar.options
})
</script>