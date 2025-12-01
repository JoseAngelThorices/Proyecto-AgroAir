<template>
  <div class="table-responsive nutrientes-container">
    <div class="section-header">
      <h2 class="section-title">Nutrientes {{ zoneName }}</h2>
    </div>

    <!-- Gráficos cuando hay datos -->
    <div v-if="hasIndicatorData">
      <v-chart
        v-if="!displayFree && charts[0] && charts[0].options"
        :option="charts[0].options"
        :autoresize="true"
      />
      <v-chart
        v-if="!displayFree && charts[1] && charts[1].options"
        :option="charts[1].options"
        :autoresize="true"
      />
      <v-chart
        v-if="!displayFree && charts[2] && charts[2].options"
        :option="charts[2].options"
        :autoresize="true"
      />
      <v-chart
        v-if="!displayFree && charts[3] && charts[3].options"
        :option="charts[3].options"
        :autoresize="true"
      />
    </div>

    <!-- Mensaje cuando no hay datos de indicadores -->
    <div v-if="!hasIndicatorData" class="no-data-warning indicator-warning">
      <div class="warning-icon">📊</div>
      <h3 class="warning-title">No hay datos de indicadores de nutrientes disponibles</h3>
      <p class="warning-message">
        Los sensores están configurados correctamente, pero no hay datos de
        indicadores de nutrientes calculados para esta zona. Esto puede deberse a que no existe una
        campaña activa o a que aún no se han generado los indicadores.
      </p>
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeMount, onMounted, onUnmounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useFarmlandsStore } from '../../../stores/farmlands'
// 🔁 Migración: usar el store de eventos en Pinia
import { useEventsStore } from '../../../stores/events'

// (Si v-chart está registrado globalmente, no necesitas importar VChart aquí)
// import VChart from 'vue-echarts'

// ECharts (vue-echarts 8.x)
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

import {
    Nutrientes2Bar,
    Nutrientes2Gauge,
    NutrientesBar,
    NutrientesGauge
} from '../../charts'

// Registrar módulos ECharts necesarios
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
const charts = ref([null, null, null, null])
const data = ref({})
const groupName = ref('group')
const zoneName = ref('')
const displayFree = ref(true)
const hasIndicatorData = ref(true)
const initialZone = ref(null)

// Computed
const farmland = computed(() => farmlandsStore.selectedFarmland)
const zones = computed(() => farmlandsStore.zones)

// Methods
const showCharts = (dataParam) => {
  if (!dataParam || !Array.isArray(dataParam) || dataParam.length === 0) {
    charts.value = [null, null, null, null]
    return
  }
  const lastItem = dataParam[dataParam.length - 1]
  if (!lastItem || typeof lastItem !== 'object') {
    charts.value = [null, null, null, null]
    return
  }
  if (typeof lastItem.n_efficiency_total === 'undefined') {
    charts.value = [null, null, null, null]
    return
  }

  charts.value = []
  let n_cultivation_daily = 0
  let n_lost_daily = 0
  let n_irrigation_daily = 0
  let k_cultivation_daily = 0
  let k_lost_daily = 0
  let k_irrigation_daily = 0
  let enable = 1

  displayFree.value = !(farmland.value?.premium)

  let i = dataParam.length - 1
  while (i > 0) {
    if (dataParam[i] && typeof dataParam[i] === 'object') {
      n_cultivation_daily += dataParam[i].n_cultivation_daily || 0
      n_lost_daily += dataParam[i].n_lost_daily || 0
      n_irrigation_daily += dataParam[i].n_irrigation_daily || 0
      k_cultivation_daily += dataParam[i].k_cultivation_daily || 0
      k_lost_daily += dataParam[i].k_lost_daily || 0
      k_irrigation_daily += dataParam[i].k_irrigation_daily || 0
    }
    i--
    if (dataParam[i] && dataParam[i].nitrogen_irrigation === 123456) enable = 0
  }

  const n_efficiency_total = lastItem.n_efficiency_total || 0
  const k_efficiency_total = lastItem.k_efficiency_total || 0

  if (enable === 1) {
    const newChart = new NutrientesBar(Math.round(n_lost_daily), Math.round(n_irrigation_daily))
    charts.value.push(newChart)

    const newChart2 = new Nutrientes2Bar(Math.round(k_lost_daily), Math.round(k_irrigation_daily))
    charts.value.push(newChart2)

    const newChart3 = new NutrientesGauge(
      Math.round(100 * (n_cultivation_daily / Math.max(1, n_irrigation_daily)))
    )
    charts.value.push(newChart3)

    const newChart4 = new Nutrientes2Gauge(
      Math.round(100 * (k_cultivation_daily / Math.max(1, k_irrigation_daily)))
    )
    charts.value.push(newChart4)
  } else {
    charts.value = [null, null, null, null]
  }
}

// Lifecycle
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
  // Suscripción con Pinia events
  stopIndicators = events.on('indicators', (payload) => {
    showCharts(payload)
  })
  stopHasIndicator = events.on('hasIndicatorData', (hasData) => {
    hasIndicatorData.value = hasData
  })
})

onUnmounted(() => {
  // Desuscribir de forma segura
  stopIndicators && stopIndicators()
  stopHasIndicator && stopHasIndicator()
})
</script>


<style scoped>
.nutrientes-container {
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
  .nutrientes-container {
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
