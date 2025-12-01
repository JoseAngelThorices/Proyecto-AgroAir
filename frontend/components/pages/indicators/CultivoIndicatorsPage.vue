<template>
  <div class="table-responsive cultivo-container">
    <div class="section-header">
      <h2 class="section-title">Cultivo {{ zoneName }}</h2>
    </div>

    <!-- Gráficos cuando hay datos -->
    <div v-if="hasIndicatorData">
      <v-chart
        v-if="!displayFree && charts[0] && charts[0].options"
        :option="charts[0].options"
        :autoresize="true"
      />
      <!--
      <v-chart v-if="!display_free" :option="charts[1].options" :autoresize="true" />
      -->
    </div>

    <!-- Mensaje cuando no hay datos de indicadores -->
    <div v-if="!hasIndicatorData" class="no-data-warning indicator-warning">
      <div class="warning-icon">📊</div>
      <h3 class="warning-title">No hay datos de indicadores de cultivo disponibles</h3>
      <p class="warning-message">
        Los sensores están configurados correctamente, pero no hay datos de
        indicadores de cultivo calculados para esta zona. Esto puede deberse a que no existe una
        campaña activa o a que aún no se han generado los indicadores.
      </p>
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeMount, onMounted, onUnmounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useFarmlandsStore } from '../../../stores/farmlands'
// 🔁 MIGRACIÓN: usar store de eventos en Pinia
import { useEventsStore } from '../../../stores/events'

// (Opcional) si el componente v-chart está registrado globalmente en main.js,
// no necesitas importar VChart aquí. Si NO lo está, descomenta la línea:
// import VChart from 'vue-echarts'

// Importaciones modulares de ECharts para vue-echarts 8.x
import { BarChart, GaugeChart, LineChart } from 'echarts/charts'
import {
    DataZoomComponent,
    GridComponent,
    LegendComponent,
    TitleComponent,
    TooltipComponent
} from 'echarts/components'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'

import { CultivoGauge } from '../../charts'

// Registrar los componentes de ECharts que vamos a usar
use([
  CanvasRenderer,
  BarChart,
  LineChart,
  GaugeChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
  DataZoomComponent
])

// Composables / stores
const route = useRoute()
const farmlandsStore = useFarmlandsStore()
const events = useEventsStore()

// Reactive data
const charts = ref([null])
const data = ref({})
const groupName = ref('group')
const zoneName = ref('')
const displayFree = ref(true)
const hasIndicatorData = ref(true)
const initialZone = ref(null)

// Computed properties
const farmland = computed(() => farmlandsStore.selectedFarmland)
const zones = computed(() => farmlandsStore.zones)

// Methods
const showCharts = (dataParam) => {
  if (!dataParam || !Array.isArray(dataParam) || dataParam.length === 0) {
    charts.value = [null]
    return
  }
  const lastItem = dataParam[dataParam.length - 1]
  if (!lastItem || typeof lastItem !== 'object') {
    charts.value = [null]
    return
  }
  if (typeof lastItem.coverage === 'undefined') {
    charts.value = [null]
    return
  }
  charts.value = []
  let index
  const dates = []
  const coverage = []
  const palo_mean = []
  let i
  let enable
  enable = 1
  index = dataParam.length
  i = 0
  displayFree.value = !(farmland.value?.premium)
  while (i < index) {
    if (dataParam[i] && typeof dataParam[i] === 'object') {
      const date = new Date(dataParam[i].created_on)
      const string = '' + date.getDate() + '/' + (date.getMonth() + 1) + '/' + date.getFullYear()
      dates.push(string)
      coverage.push(Math.round(dataParam[i].coverage_max || 0))
      palo_mean.push(Math.round(dataParam[i].coverage_average || 0))
      if (dataParam[i].coverage_average === 123456) enable = 0
    }
    i++
  }
  if (enable === 1 && lastItem.coverage !== undefined) {
    const newChart = new CultivoGauge(Math.round(lastItem.coverage))
    charts.value.push(newChart)
  } else {
    charts.value = [null]
  }
}

// Lifecycle hooks
onBeforeMount(() => {
  if (route.params.zone) {
    initialZone.value = route.params.zone
    if (farmland.value && farmland.value.premium) {
      if (zones.value && zones.value.length > 1) {
        for (let i = 0; i < zones.value.length; i++) {
          if (zones.value[i].id == initialZone.value) zoneName.value = zones.value[i].name
        }
      } else if (zones.value && zones.value.length > 0) {
        zoneName.value = zones.value[0].name
      }
    } else if (farmland.value) {
      zoneName.value = farmland.value.name
    }
  }
})

let stopIndicators, stopHasIndicator
onMounted(() => {
  // suscripciones con Pinia events
  stopIndicators = events.on('indicators', (payload) => {
    showCharts(payload)
  })
  stopHasIndicator = events.on('hasIndicatorData', (hasData) => {
    hasIndicatorData.value = hasData
  })
})

onUnmounted(() => {
  // desuscribir de forma segura
  stopIndicators && stopIndicators()
  stopHasIndicator && stopHasIndicator()
  // limpiar gráficos al desmontar
  charts.value = [null]
})
</script>


<style scoped>
.cultivo-container {
  background: #fff;
  padding: 20px;
  border-radius: 12px;
  margin-bottom: 20px;
}

.section-header {
  margin-bottom: 24px;
  padding: 0 4px;
  text-align: center;
}

.section-title {
  font-size: 1.5em;
  font-weight: 700;
  color: #1e40af;
  margin: 0;
  letter-spacing: 0.02em;
  text-transform: capitalize;
}

.no-data-warning {
  background: linear-gradient(135deg, #fef3cd 0%, #fff3cd 100%);
  border: 1px solid #ffd700;
  border-radius: 12px;
  padding: 24px;
  margin: 32px 16px;
  text-align: center;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.no-data-warning.indicator-warning {
  background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
  border: 1px solid #3b82f6;
}

.warning-icon {
  font-size: 3em;
  color: #f59e0b;
  margin-bottom: 16px;
  display: block;
}

.no-data-warning.indicator-warning .warning-icon {
  color: #2563eb;
}

.warning-title {
  font-size: 1.4em;
  font-weight: 700;
  color: #92400e;
  margin-bottom: 8px;
  text-transform: capitalize;
}

.no-data-warning.indicator-warning .warning-title {
  color: #1e40af;
}

.warning-message {
  font-size: 1.1em;
  color: #78350f;
  line-height: 1.5;
  margin: 0;
}

.no-data-warning.indicator-warning .warning-message {
  color: #1e3a8a;
}

@media (max-width: 768px) {
  .cultivo-container {
    padding: 16px;
  }
  
  .section-title {
    font-size: 1.3em;
  }
  
  .no-data-warning {
    margin: 24px 12px;
    padding: 20px;
  }
  
  .warning-icon {
    font-size: 2.5em;
  }
  
  .warning-title {
    font-size: 1.2em;
  }
  
  .warning-message {
    font-size: 1em;
  }
}
</style>
