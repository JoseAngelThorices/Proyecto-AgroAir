<template>
  <div class="mobile-chart-view">
    <!-- Sensor Type Tabs -->
    <div class="sensor-tabs">
      <div class="tabs-container">
        <button
          class="tab-button view-all-btn"
          :class="{ active: showAllCharts }"
          @click="handleViewAllCharts"
        >
         Ver todas
        </button>
        <button
          v-for="sensorType in sensorTypes"
          :key="sensorType.code"
          :class="['tab-button', { active: !showAllCharts && selectedSensorType === sensorType.code }]"
          @click="handleSensorTypeChange(sensorType.code)"
        >
          {{ getShortName(sensorType.name) }}
        </button>
      </div>
    </div>

    <!-- Zone Navigation -->
    <div class="zone-navigation" v-if="!showAllCharts && zones.length > 1">
      <button
        class="nav-button prev"
        @click="goToPreviousZone"
        :disabled="currentZoneIndex === 0"
        :aria-label="'Zona anterior'"
      >
        ‹
      </button>

      <div class="zone-info">
        <div class="zone-name">{{ selectedZone }}</div>
        <div class="zone-counter">{{ currentZoneIndex + 1 }} / {{ zones.length }}</div>
      </div>

      <button
        class="nav-button next"
        @click="goToNextZone"
        :disabled="currentZoneIndex === zones.length - 1"
        :aria-label="'Zona siguiente'"
      >
        ›
      </button>
    </div>

    <!-- All Charts View -->
    <div v-if="showAllCharts" class="all-charts-container">
      <div 
        v-for="(chart, index) in props.charts" 
        :key="index" 
        class="chart-area"
      >
        <div class="chart-header">
          <h3 class="chart-title">{{ chart.name }}</h3>
        </div>
        <div class="chart-content">
          <HistogramChart
            v-if="chartsReady"
            :chart-data="chart"
            :group="'sensors'"
            :is-desktop="false"
            height="400px"
            width="100%"
            :loading="!chartsReady"
            class="mobile-chart"
          />
        </div>
      </div>
    </div>

    <!-- Single Chart Area -->
    <div class="chart-area" v-if="!showAllCharts && currentSensorType && currentZone">
      <div class="chart-header">
        <h3 class="chart-title">{{ currentSensorType.name }}</h3>
        <div class="chart-actions" v-if="allowsComparison">
          <!-- Botón para añadir zona de comparación -->
          <button
            v-if="!hasComparisonZone"
            class="action-button add-zone"
            @click="handleAddZoneClick"
            :aria-label="'Añadir zona para comparar'"
          >
            +
          </button>

          <!-- Botón para quitar zona de comparación -->
          <button
            v-else
            class="action-button remove-zone"
            @click="handleRemoveComparisonZone(comparisonZones[0])"
            :aria-label="'Quitar zona de comparación'"
          >
            ×
          </button>

          <!-- Botón para ver comparación completa (oculto para gráficos de barras) -->
          <button
            v-if="!isBarChart"
            class="action-button compare-all"
            @click="handleOpenComparisonModal"
            :aria-label="'Ver comparación completa'"
          >
            📊
          </button>
        </div>
      </div>

      <!-- Zone Selector (cuando se hace click en +) -->
      <div v-if="showZoneSelector" class="zone-selector">
        <h4>Seleccionar zona para comparar:</h4>
        <div class="zone-options">
          <button
            v-for="zone in zones"
            :key="zone.name"
            v-show="zone.name !== selectedZone"
            class="zone-option"
            @click="handleAddComparisonZone(zone.name)"
          >
            {{ zone.name }}
          </button>
        </div>
      </div>

      <!-- Chart -->
      <div class="chart-content">
        <HistogramChart
          v-if="chartsReady"
          :chart-data="chartDataForDisplay"
          :group="'sensors'"
          :is-desktop="false"
          :height="hasComparisonZone ? '500px' : '400px'"
          width="100%"
          :loading="!chartsReady"
          class="mobile-chart"
        />
      </div>


    </div>
  </div>
</template>

<script setup>
import { HistogramChart } from '@/components/charts/base'
import Swal from 'sweetalert2'
import { computed, ref } from 'vue'

// Props
const props = defineProps({
  charts: { type: Array, default: () => [] },
  chartsReady: { type: Boolean, default: false },
  selectedSensorType: { type: String, default: '' },
  selectedZone: { type: String, default: '' },
  comparisonZones: { type: Array, default: () => [] }
})

// Emits
const emit = defineEmits([
  'sensor-type-change',
  'zone-change',
  'add-comparison-zone',
  'remove-comparison-zone',
  'open-comparison-modal'
])

// Local state
const showZoneSelector = ref(false)
const showAllCharts = ref(true)

// Computed
const sensorTypes = computed(() => {
  // Agrupar charts por code único para evitar tabs duplicados
  const grouped = {}
  props.charts.forEach(chart => {
    if (!grouped[chart.code]) {
      grouped[chart.code] = {
        code: chart.code,
        name: chart.name,
        unit: chart.unit,
        color: chart.color,
        charts: [] // Todos los charts de este tipo
      }
    }
    grouped[chart.code].charts.push(chart)
  })
  return Object.values(grouped)
})

const currentSensorType = computed(() => {
  return sensorTypes.value.find(type => type.code === props.selectedSensorType)
})

const zones = computed(() => {
  if (!currentSensorType.value) return []

  // Para tipos como "humidity" que tienen múltiples profundidades por zona
  if (currentSensorType.value.code === 'humidity') {
    // Agrupar series por zona real (invernadero)
    const zoneGroups = {}
    let hasZoneNames = false // Flag para detectar si hay nombres de zona
    let chartDateFormat = 'time' // ✅ Preservar dateFormat del primer chart

    currentSensorType.value.charts.forEach(chart => {
      // ✅ Capturar dateFormat del primer chart
      if (!chartDateFormat && chart.dateFormat) {
        chartDateFormat = chart.dateFormat
      }
      
      chart.series.forEach(series => {
        // Extraer el nombre de la zona del series.name
        // Ej: "10cm invernadero 12" -> "invernadero 12"
        // Ej: "10 cm " -> sin zona (solo profundidad)
        const zoneMatch = series.name.match(/(?:10\s*cm|30\s*cm)\s+(.+)/i)
        const zoneName = zoneMatch ? zoneMatch[1].trim() : null
        
        // Si encontramos al menos un nombre de zona, marcamos el flag
        if (zoneName) {
          hasZoneNames = true
        }
        
        // Para series que solo tienen profundidad (ej: "10 cm "), usar una zona virtual
        const finalZoneName = zoneName || 'Zona única'

        if (!zoneGroups[finalZoneName]) {
          zoneGroups[finalZoneName] = {
            name: finalZoneName,
            series: [],
            dateFormat: chart.dateFormat || 'time'  // ✅ Preservar dateFormat
          }
        }
        zoneGroups[finalZoneName].series.push({
          ...series,
          depth: series.name.match(/^(10\s*cm|30\s*cm)/i)?.[0]?.trim() || ''
        })
      })
    })

    const groupedZones = Object.values(zoneGroups)
    
    // 🔥 CASO ESPECIAL: Si no hay nombres de zona (todas las series son solo profundidad),
    // todas las series pertenecen a una sola zona virtual
    if (!hasZoneNames && groupedZones.length === 1) {
      // Retornar una sola zona con todas las series
      return [{
        name: 'Zona única',
        series: groupedZones[0].series,
        isSingleZone: true,
        dateFormat: chartDateFormat  // ✅ Preservar dateFormat
      }]
    }

    return groupedZones
  }

  // Para otros tipos, cada chart representa una zona
  return currentSensorType.value.charts.map(chart => ({
    name: chart.series[0]?.name || 'Sin nombre',
    series: chart.series,
    dateFormat: chart.dateFormat  // ✅ Preservar dateFormat del chart original
  }))
})

const currentZone = computed(() => {
  return zones.value.find(zone => zone.name === props.selectedZone)
})

const currentZoneIndex = computed(() => {
  return zones.value.findIndex(zone => zone.name === props.selectedZone)
})

const hasComparisonZone = computed(() => {
  return props.comparisonZones.length > 0
})

const comparisonZones = computed(() => {
  return props.comparisonZones
})

// Tipos de sensores que permiten comparación
const allowsComparison = computed(() => {
  if (!currentSensorType.value) return false
  
  const comparableTypes = ['spraying-irrigation', 'humidity', 'drainage', 'conductivity']
  
  // No permitir comparación si solo hay una zona
  if (zones.value.length < 2) {
    return false
  }
  
  return comparableTypes.includes(currentSensorType.value.code)
})

// Verificar si el gráfico actual es de tipo barra (bar)
const isBarChart = computed(() => {
  if (!currentSensorType.value || !currentSensorType.value.charts) return false
  
  // Verificar si alguna serie del tipo de sensor actual es de tipo 'bar'
  return currentSensorType.value.charts.some(chart => 
    chart.series.some(series => series.chart_type === 'bar')
  )
})

const chartDataForDisplay = computed(() => {
  if (!currentSensorType.value || !currentZone.value) return null

  // Si hay zona de comparación, integrar ambas zonas en un solo gráfico
  if (hasComparisonZone.value) {
    const selectedZoneName = props.selectedZone
    const comparisonZoneName = props.comparisonZones[0]
    
    // Para humidity, necesitamos acceder directamente a los charts originales
    // porque las series ya vienen con los nombres correctos de los charts
    if (currentSensorType.value.code === 'humidity') {
      const transformedSeries = []
      
      // Recorrer todos los charts y filtrar solo las series de las zonas que queremos comparar
      currentSensorType.value.charts.forEach(chart => {
        chart.series.forEach(series => {
          // Extraer el nombre de la zona del series.name (formato: "10cm invernadero 12")
          const zoneMatch = series.name.match(/(?:10cm|30cm)\s+(.+)/i)
          const zoneName = zoneMatch ? zoneMatch[1].trim() : series.name
          const depth = series.name.match(/^(10cm|30cm)/i)?.[1] || ''
          
          // Solo incluir si es la zona seleccionada o la zona de comparación
          if (zoneName === selectedZoneName || zoneName === comparisonZoneName) {
            transformedSeries.push({
              ...series,
              name: depth ? `${depth} - ${zoneName}` : zoneName,
              chart_type: series.chart_type || 'line'
            })
          }
        })
      })
      
      // 🔥 ALINEACIÓN TEMPORAL: Unificar el rango temporal de todas las series
      // Recopilar todos los timestamps únicos de todas las series
      const allTimestamps = new Set()
      transformedSeries.forEach(series => {
        series.data.forEach(point => {
          allTimestamps.add(point.name) // timestamp está en point.name
        })
      })
      
      // Ordenar timestamps
      const sortedTimestamps = Array.from(allTimestamps).sort((a, b) => a - b)
      
      // Simplemente usar los datos tal cual - el eje X tipo 'time' manejará las diferentes series
      const alignedSeries = transformedSeries
      
      // Aplicar colores negro y azul para móvil en modo comparación
      const mobileComparisonColors = ['#000000', '#2969B0']
      
      return {
        ...currentSensorType.value,
        name: `${currentSensorType.value.name} - Comparativa`,
        code: currentSensorType.value.code,
        series: alignedSeries,
        dateFormat: 'time',
        color: mobileComparisonColors  // Sobrescribir paleta de colores para móvil
      }
    }
    
    // Para otros tipos de gráficos (no humidity)
    const selectedZoneData = currentZone.value
    const comparisonZone = zones.value.find(z => z.name === comparisonZoneName)
    
    if (!comparisonZone) {
      // Si no se encuentra la zona de comparación, mostrar solo la seleccionada
      return {
        ...currentSensorType.value,
        name: currentSensorType.value.name,
        code: currentSensorType.value.code,
        series: currentZone.value.series
      }
    }

    // Detectar si el gráfico original es de barras o líneas
    const isBarChart = selectedZoneData.series.some(s => s.chart_type === 'bar')
    
    // Transformar series integrando ambas zonas
    const transformedSeries = []
    
    // Procesar cada serie de la zona seleccionada
    selectedZoneData.series.forEach(serie => {
      transformedSeries.push({
        ...serie,
        name: selectedZoneName,
        chart_type: isBarChart ? 'bar' : (serie.chart_type || 'line')
      })
    })
    
    // Procesar cada serie de la zona de comparación
    comparisonZone.series.forEach(serie => {
      transformedSeries.push({
        ...serie,
        name: comparisonZoneName,
        chart_type: isBarChart ? 'bar' : (serie.chart_type || 'line')
      })
    })

    // Determinar si usar eje 'time' o 'category'
    // Usar 'time' para gráficos con dateFormat 'time' (como drenaje, temperatura, etc.)
    // donde los timestamps pueden no coincidir exactamente entre zonas
    // Obtener dateFormat del primer chart del tipo
    const originalDateFormat = currentSensorType.value.charts?.[0]?.dateFormat || currentSensorType.value.dateFormat
    const useTimeAxis = originalDateFormat === 'time'
    
    let finalSeries = transformedSeries
    let finalDateFormat = currentSensorType.value.dateFormat
    
    if (useTimeAxis) {
      // Para gráficos con eje 'time', NO alinear - simplemente mantener datos originales
      // ECharts manejará automáticamente diferentes timestamps en el mismo eje temporal
      finalSeries = transformedSeries
      finalDateFormat = 'time'
    } else {
      // Para gráficos con eje 'category' (dateFormat 'date'), alinear timestamps
      // Recopilar todos los timestamps únicos
      const allTimestamps = new Set()
      transformedSeries.forEach(series => {
        series.data.forEach(point => {
          allTimestamps.add(point.name)
        })
      })
      
      // Ordenar timestamps
      const sortedTimestamps = Array.from(allTimestamps).sort((a, b) => a - b)
      
      // Alinear cada serie con todos los timestamps
      finalSeries = transformedSeries.map(series => {
        const dataMap = new Map()
        series.data.forEach(point => {
          dataMap.set(point.name, point.value)
        })
        
        const alignedData = sortedTimestamps.map(timestamp => {
          if (dataMap.has(timestamp)) {
            return {
              name: timestamp,
              value: dataMap.get(timestamp)
            }
          } else {
            // Para barras usar 0, para líneas usar null
            const fillValue = isBarChart ? 0 : null
            return {
              name: timestamp,
              value: [timestamp, fillValue]
            }
          }
        })
        
        return {
          ...series,
          data: alignedData
        }
      })
      
      finalDateFormat = 'date'
    }

    // Aplicar colores negro y azul para móvil en modo comparación
    const mobileComparisonColors = ['#000000', '#2969B0']
    
    return {
      ...currentSensorType.value,
      name: `${currentSensorType.value.name} - Comparativa`,
      code: currentSensorType.value.code,
      series: finalSeries,
      dateFormat: finalDateFormat,
      color: mobileComparisonColors  // Sobrescribir paleta de colores para móvil
    }
  }

  // Si no hay comparación, mostrar solo la zona seleccionada
  // ✅ Obtener dateFormat del chart original (no del tipo agrupado)
  const currentChart = currentSensorType.value.charts.find(chart => 
    chart.series[0]?.name === props.selectedZone
  )
  
  return {
    ...currentSensorType.value,
    name: currentSensorType.value.name,
    code: currentSensorType.value.code,
    series: currentZone.value.series,
    dateFormat: currentZone.value.dateFormat || currentChart?.dateFormat || 'time'  // ✅ Usar dateFormat del chart original
  }
})

// Methods
const getShortName = (name) => {
  // Acortar nombres largos para mobile
  const shortNames = {
    'Temperatura del aire': 'Temp',
    'Humedad relativa del aire': 'Hum Rel',
    'Humedad del suelo': 'Hum Suelo',
    'Riego aplicado (parcela)': 'Riego',
    'Numero de riegos al día': 'N° Riegos',
    'Conductividad Eléctrica riego': 'CE Riego',
    'Volumen de drenaje (cubeta)': 'Drenaje',
    'Radiación solar': 'Radiación'
  }
  return shortNames[name] || name
}

const handleSensorTypeChange = (sensorType) => {
  showZoneSelector.value = false
  showAllCharts.value = false
  emit('sensor-type-change', sensorType)
}

const handleViewAllCharts = () => {
  showAllCharts.value = true
  showZoneSelector.value = false
}

const goToPreviousZone = () => {
  if (currentZoneIndex.value > 0) {
    const newZone = zones.value[currentZoneIndex.value - 1].name
    emit('zone-change', newZone)
  }
}

const goToNextZone = () => {
  if (currentZoneIndex.value < zones.value.length - 1) {
    const newZone = zones.value[currentZoneIndex.value + 1].name
    emit('zone-change', newZone)
  }
}

const handleAddZoneClick = () => {
  // Verificar si hay suficientes zonas para comparar
  if (zones.value.length < 2) {
    Swal.fire({
      icon: 'warning',
      title: 'Zonas insuficientes',
      text: 'No hay suficientes zonas para comparar. Se necesitan al menos 2 zonas disponibles.',
      confirmButtonText: 'Entendido',
      confirmButtonColor: '#2563eb',
      customClass: {
        popup: 'swal-sensors-warning'
      }
    })
    return
  }
  
  // Si hay suficientes zonas, mostrar el selector
  showZoneSelector.value = !showZoneSelector.value
}

const handleAddComparisonZone = (zone) => {
  showZoneSelector.value = false
  emit('add-comparison-zone', zone)
}

const handleRemoveComparisonZone = (zone) => {
  emit('remove-comparison-zone', zone)
}

const handleOpenComparisonModal = () => {
  showZoneSelector.value = false
  
  // Verificar si hay suficientes zonas para comparar
  if (zones.value.length < 2) {
    Swal.fire({
      icon: 'warning',
      title: 'Zonas insuficientes',
      text: 'No hay suficientes zonas para comparar. Se necesitan al menos 2 zonas disponibles.',
      confirmButtonText: 'Entendido',
      confirmButtonColor: '#2563eb',
      customClass: {
        popup: 'swal-sensors-warning'
      }
    })
    return
  }
  
  emit('open-comparison-modal')
}

const getSeriesColor = (index) => {
  // Colores de la paleta por defecto de ECharts (mismo orden que en generalConfig.js)
  const colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc']
  return colors[index % colors.length]
}
</script>
