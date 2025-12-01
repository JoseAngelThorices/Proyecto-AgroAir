<template>
  <div class="charts-container">
    <!-- ✅ NUEVO: Usar HistogramChart wrapper -->
    <div 
      v-for="(chartConfig, index) in props.charts" 
      :key="chartConfig?.id ?? chartConfig?.code ?? index" 
      class="chart-card"
    >
      <div class="chart-header">
        <div class="chart-icon-title">
          <h2 class="chart-title">{{ chartConfig.name }}</h2>
        </div>
      </div>
      
      <div class="chart-content">
        <!-- ✅ Wrapper Vue en vez de VChart directo -->
        <HistogramChart
          v-if="chartConfig && chartsReady"
          :chart-data="chartConfig"
          :group="chartConfig.group || 'sensors'"
          height="350px"
          width="100%"
          :loading="!chartsReady"
          @chart-ready="handleChartReady(chartConfig, $event)"
          :ref="(el) => { chartRefs[index] = el }"
          class="modern-chart"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { HistogramChart } from '@/components/charts/base'
import { nextTick, ref as vueRef, watch } from 'vue'

const props = defineProps({
  charts: { type: Array, default: () => [] },
  chartsReady: { type: Boolean, default: false }
})

// Refs a los componentes HistogramChart
const chartRefs = vueRef([])

// ✅ Handler cuando un chart está listo
const handleChartReady = (chartConfig, { chartInstance, histogram }) => {
  // Chart ready
}

// ✅ Optimización: resize charts cuando estén listos
watch(
  () => props.chartsReady,
  async (ready) => {
    if (!ready) return
    
    await nextTick()
    
    // Forzar resize de todos los charts
    chartRefs.value.forEach((chartWrapper) => {
      try {
        // El wrapper expone el método resize()
        chartWrapper?.resize()
      } catch (e) {
        console.error('Error resizing chart:', e)
      }
    })
  },
  { immediate: true }
)
</script>
