<template>
  <Teleport to="body">
    <div class="comparison-modal-overlay" @click="handleClose">
      <div class="comparison-modal" @click.stop>
        <!-- Modal Header -->
        <div class="modal-header">
          <h2 class="modal-title">
            Todas las zonas
          </h2>
          <button
            class="close-button"
            @click="handleClose"
            aria-label="Cerrar modal"
          >
            ×
          </button>
        </div>

        <!-- Modal Content -->
        <div class="modal-content">
          <div class="chart-container">
            <HistogramChart
              v-if="chartsReady && currentChart"
              :chart-data="currentChart"
              :group="currentChart.group || 'sensors'"
              height="400px"
              width="100%"
              :loading="!chartsReady"
              class="comparison-chart"
            />
          </div>


        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { HistogramChart } from '@/components/charts/base'
import { computed } from 'vue'

// Props
const props = defineProps({
  charts: { type: Array, default: () => [] },
  chartsReady: { type: Boolean, default: false },
  selectedSensorType: { type: String, default: '' },
  selectedZone: { type: String, default: '' },
  comparisonZones: { type: Array, default: () => [] }
})

// Emits
const emit = defineEmits(['close'])

// Computed
const currentChart = computed(() => {
  // Obtener todos los charts del tipo seleccionado
  const chartsOfType = props.charts.filter(chart => chart.code === props.selectedSensorType)
  
  if (chartsOfType.length === 0) return null
  
  // Si hay zonas de comparación, integrar solo la zona seleccionada y la zona de comparación
  if (props.comparisonZones.length > 0 && props.selectedZone) {
    const isHumidity = props.selectedSensorType === 'humidity'
    
    // Para humedad, agrupar series por zona (extrayendo el nombre de la zona del series.name)
    if (isHumidity) {
      const allSeries = []
      chartsOfType.forEach(chart => {
        chart.series.forEach(series => {
          // Extraer zona y profundidad de series como "10cm invernadero 12"
          const match = series.name.match(/^(10cm|30cm)\s+(.+)$/i)
          if (match) {
            const depth = match[1]
            const zoneName = match[2].trim()
            
            // Solo incluir si es la zona seleccionada o la zona de comparación
            if (zoneName === props.selectedZone || zoneName === props.comparisonZones[0]) {
              allSeries.push({
                ...series,
                name: `${depth} - ${zoneName}`,
                depth: depth,
                zoneName: zoneName
              })
            }
          }
        })
      })
      
      if (allSeries.length > 0) {
        return {
          ...chartsOfType[0],
          name: `${chartsOfType[0].name} - Comparativa`,
          series: allSeries,
          dateFormat: 'time' // Humedad siempre usa eje temporal
        }
      }
    } else {
      // Para otros tipos de gráficos
      const selectedZoneChart = chartsOfType.find(chart => 
        chart.series.some(s => s.name.includes(props.selectedZone))
      )
      const comparisonZoneChart = chartsOfType.find(chart => 
        chart.series.some(s => s.name.includes(props.comparisonZones[0]))
      )
      
      if (selectedZoneChart && comparisonZoneChart) {
        // Combinar las series de ambas zonas
        const combinedSeries = [
          ...selectedZoneChart.series.map(s => ({
            ...s,
            name: props.selectedZone
          })),
          ...comparisonZoneChart.series.map(s => ({
            ...s,
            name: props.comparisonZones[0]
          }))
        ]
        
        // Determinar dateFormat basado en el tipo de gráfico
        const useTimeAxis = selectedZoneChart.dateFormat === 'time'
        
        return {
          ...selectedZoneChart,
          name: `${selectedZoneChart.name} - Comparativa`,
          series: combinedSeries,
          dateFormat: useTimeAxis ? 'time' : 'date'
        }
      }
    }
  }
  
  // Si no hay comparación o no se encuentra, combinar todas las series del tipo
  const allSeries = []
  chartsOfType.forEach(chart => {
    allSeries.push(...chart.series)
  })
  
  return {
    ...chartsOfType[0],
    series: allSeries
  }
})

// Methods
const handleClose = () => {
  emit('close')
}

const getZoneColor = (index) => {
  // Colores diferenciados para las zonas
  const colors = [
    '#F5275E', '#27E0F5', '#2E7D32', '#0A75AD', '#D13F00',
    '#9E754B', '#2b4c7e', '#F59E0B', '#10B981', '#EF4444'
  ]
  return colors[index % colors.length]
}
</script>
