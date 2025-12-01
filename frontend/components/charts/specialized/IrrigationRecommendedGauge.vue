<!-- ========================================== -->
<!-- IrrigationRecommendedGauge.vue -->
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
import { Riego4Gauge } from '@/components/charts/config/irrigationConfig'
import { computed } from 'vue'
import BaseChart from '../base/BaseChart.vue'

const props = defineProps({
  value: {
    type: Number,
    required: true,
    validator: (v) => v >= 0 && v <= 100
  },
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

const chartOptions = computed(() => {
  const gauge = new Riego4Gauge(props.value, props.overrides)
  return gauge.options
})
</script>
