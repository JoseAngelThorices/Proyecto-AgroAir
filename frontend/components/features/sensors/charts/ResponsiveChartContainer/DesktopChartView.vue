<template>
  <div class="desktop-chart-view">
    <div class="charts-grid">
      <div
        v-for="(sensorType, index) in sensorTypes"
        :key="sensorType.code || index"
        class="chart-card"
      >
        <div class="chart-header">
          <!-- Botón anterior (solo para irrigation y conductivity) -->
          <button
            v-if="requiresNavigation(sensorType.code)"
            class="nav-button prev"
            @click="goToPreviousZone(sensorType.code)"
            :disabled="getCurrentZoneIndex(sensorType.code) === 0"
            :aria-label="'Zona anterior'"
          >
            ‹
          </button>
          
          <h3 class="chart-title">
            {{ getChartTitle(sensorType) }}
          </h3>
          
          <!-- Botón siguiente (solo para irrigation y conductivity) -->
          <button
            v-if="requiresNavigation(sensorType.code)"
            class="nav-button next"
            @click="goToNextZone(sensorType.code)"
            :disabled="getCurrentZoneIndex(sensorType.code) === sensorType.charts.length - 1"
            :aria-label="'Zona siguiente'"
          >
            ›
          </button>
          
          <div class="chart-info" v-if="!requiresNavigation(sensorType.code)">
            <span class="zones-count">{{ getTotalZones(sensorType) }} zonas</span>
          </div>
        </div>

        <div class="chart-content">
          <HistogramChart
            v-if="chartsReady && getChartDataForDisplay(sensorType)"
            :chart-data="getChartDataForDisplay(sensorType)"
            :group="'sensors'"
            :is-desktop="true"
            height="450px"
            width="100%"
            :loading="!chartsReady"
            class="desktop-chart"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { HistogramChart } from '@/components/charts/base';
import { computed, reactive } from 'vue';

// Props
const props = defineProps({
  charts: { type: Array, default: () => [] },
  chartsReady: { type: Boolean, default: false }
})

// Estado para la navegación por zonas (solo para irrigation y conductivity)
const navigationState = reactive({
  irrigation: 0,
  conductivity: 0
})

// Computed
const sensorTypes = computed(() => {
  // Agrupar charts por code único
  const grouped = {}

  props.charts.forEach(chart => {
    // Asegurarse de que el chart tenga un código válido
    const code = chart.code || 'unknown'
    
    if (!grouped[code]) {
      grouped[code] = {
        code: code,
        name: chart.name,
        unit: chart.unit,
        color: chart.color,
        charts: [] // Todos los charts de este tipo
      }
    }
    grouped[code].charts.push(chart)
  })

  // Crear chartData combinado para cada tipo de sensor
  const result = Object.values(grouped).map(sensorType => ({
    ...sensorType,
    chartData: createCombinedChartData(sensorType)
  }))
  
  return result
})

const getTotalZones = (sensorType) => {
  if (sensorType.code === 'humidity') {
    // Para humidity, contar zonas únicas (invernaderos)
    const zoneNames = new Set()
    sensorType.charts.forEach(chart => {
      chart.series.forEach(series => {
        const zoneMatch = series.name.match(/(?:10cm|30cm)\s+(.+)/i)
        const zoneName = zoneMatch ? zoneMatch[1].trim() : series.name
        zoneNames.add(zoneName)
      })
    })
    return zoneNames.size
  }

  // Para otros tipos, cada chart es una zona
  return sensorType.charts.length
}

// Verificar si un tipo de sensor requiere navegación
const requiresNavigation = (sensorCode) => {
  return sensorCode === 'irrigation' || sensorCode === 'conductivity'
}

// Obtener el índice actual de la zona para un tipo de sensor
const getCurrentZoneIndex = (sensorCode) => {
  return navigationState[sensorCode] || 0
}

// Navegar a la zona anterior
const goToPreviousZone = (sensorCode) => {
  if (navigationState[sensorCode] > 0) {
    navigationState[sensorCode]--
  }
}

// Navegar a la siguiente zona
const goToNextZone = (sensorCode) => {
  navigationState[sensorCode]++
}

// Obtener el título del gráfico (con nombre de zona para irrigation y conductivity)
const getChartTitle = (sensorType) => {
  return sensorType.name
}

// Obtener los datos del gráfico para mostrar
const getChartDataForDisplay = (sensorType) => {
  if (requiresNavigation(sensorType.code)) {
    // Para irrigation y conductivity, mostrar solo la zona actual
    const currentIndex = getCurrentZoneIndex(sensorType.code)
    const currentChart = sensorType.charts[currentIndex]
    
    if (!currentChart) return null
    
    return {
      name: sensorType.name,
      code: sensorType.code,
      unit: sensorType.unit,
      color: sensorType.color,
      min: currentChart.min ?? null,
      max: currentChart.max ?? null,
      dateFormat: currentChart.dateFormat ?? 'date',
      showChart: currentChart.showChart ?? true,
      showTable: currentChart.showTable ?? true,
      format: currentChart.format ?? {},
      series: currentChart.series
    }
  }
  
  // Para otros tipos, usar el chartData combinado
  return sensorType.chartData
}

const createCombinedChartData = (sensorType) => {
  // Siempre combinar todas las series de todas las zonas en un solo gráfico
  const allSeries = []
  
  sensorType.charts.forEach((chart, chartIndex) => {
    if (chart.series && Array.isArray(chart.series)) {
      chart.series.forEach(series => {
        allSeries.push(series)
      })
    }
  })

  // Obtener las propiedades del primer chart para usar como base
  const firstChart = sensorType.charts[0]
  
  // Para gráficos de barras (irrigation, conductivity), usar 'date' como spraying-irrigation
  // y alinear los timestamps para que compartan las mismas categorías del eje X
  const barChartTypes = ['irrigation', 'conductivity']
  const isBarChart = barChartTypes.includes(sensorType.code)
  
  let finalSeries = allSeries
  let finalDateFormat = firstChart?.dateFormat ?? 'date'
  
  if (isBarChart) {
    // Para gráficos de barras, forzar dateFormat a 'date' (igual que spraying-irrigation)
    finalDateFormat = 'date'
    
    // Recopilar todos los timestamps únicos de todas las series
    const allTimestamps = new Set()
    allSeries.forEach(series => {
      series.data.forEach(point => {
        allTimestamps.add(point.name || point.value[0])
      })
    })
    
    // Ordenar timestamps
    const sortedTimestamps = Array.from(allTimestamps).sort((a, b) => a - b)
    
    // Alinear cada serie con todos los timestamps
    finalSeries = allSeries.map(series => {
      const dataMap = new Map()
      series.data.forEach(point => {
        const timestamp = point.name || point.value[0]
        dataMap.set(timestamp, point.value)
      })
      
      const alignedData = sortedTimestamps.map(timestamp => {
        if (dataMap.has(timestamp)) {
          return {
            name: timestamp,
            value: dataMap.get(timestamp)
          }
        } else {
          // Para barras usar 0 en timestamps donde no hay datos
          return {
            name: timestamp,
            value: [timestamp, 0]
          }
        }
      })
      
      return {
        ...series,
        data: alignedData
      }
    })
  }
  
  return {
    name: sensorType.name,
    code: sensorType.code,
    unit: sensorType.unit,
    color: sensorType.color,
    min: firstChart?.min ?? null,
    max: firstChart?.max ?? null,
    dateFormat: finalDateFormat,
    showChart: firstChart?.showChart ?? true,
    showTable: firstChart?.showTable ?? true,
    format: firstChart?.format ?? {},
    series: finalSeries
  }
}
</script>