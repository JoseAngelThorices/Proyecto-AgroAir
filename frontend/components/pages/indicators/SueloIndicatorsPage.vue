<template>
  <div class="table-responsive suelo-container">
    <div class="section-header">
      <h2 class="section-title">Suelo {{ zoneName }}</h2>
    </div>

    <!-- Gráficos cuando hay datos -->
    <div v-if="hasIndicatorData">
      <v-chart
        v-if="!display_free && charts[0] && charts[0].options"
        :option="charts[0].options"
        :autoresize="true"
      />
      <v-chart
        v-if="!display_free && charts[1] && charts[1].options"
        :option="charts[1].options"
        :autoresize="true"
      />
    </div>

    <!-- Mensaje cuando no hay datos de indicadores -->
    <div v-if="!hasIndicatorData" class="no-data-warning indicator-warning">
      <div class="warning-icon">📊</div>
      <h3 class="warning-title">No hay datos de indicadores de suelo disponibles</h3>
      <p class="warning-message">
        Los sensores están configurados correctamente, pero no hay datos de
        indicadores de suelo calculados para esta zona. Esto puede deberse a que no existe una
        campaña activa o a que aún no se han generado los indicadores.
      </p>
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeMount, onMounted, onUnmounted, ref } from 'vue'
import { useRoute } from 'vue-router'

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

// Charts y stores propios
import { useFarmlandsStore } from '../../../stores/farmlands'
import { SueloGauge, SueloLine } from '../../charts'
// 🔁 Migración: usar store de eventos de Pinia
import { useEventsStore } from '../../../stores/events'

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

const route = useRoute()
const farmlandsStore = useFarmlandsStore()
const events = useEventsStore()

const farmland = computed(() => farmlandsStore.selectedFarmland)
const zones = computed(() => farmlandsStore.zones)

// State
const charts = ref([null, null])
const data = ref({})
const groupName = ref('group')
const zoneName = ref('')
const display_free = ref(true)
const hasIndicatorData = ref(true)
const initialZone = ref(null)

// Methods
const showCharts = (arr) => {
  if (!arr || !Array.isArray(arr) || arr.length === 0) {
    charts.value = [null, null]
    return
  }
  const lastItem = arr[arr.length - 1]
  if (!lastItem || typeof lastItem !== 'object') {
    charts.value = [null, null]
    return
  }
  if (typeof lastItem.humidity_average === 'undefined') {
    charts.value = [null, null]
    return
  }

  charts.value = []
  const dates = []
  const max = []
  const min = []
  const cap_camp = []
  const sensor = []
  let enable = 1

  display_free.value = !(farmland.value?.premium)

  let i, acc
  if (arr.length > 7) {
    acc = 7
    i = arr.length - 7
  } else {
    acc = arr.length
    i = 0
  }

  while (acc > 0) {
    if (arr[i] && typeof arr[i] === 'object') {
      const d = new Date(arr[i].created_on)
      const label = `${d.getDate()}/${d.getMonth() + 1}/${d.getFullYear()}`
      dates.push(label)
      max.push(arr[i].nap_30 || 0)
      cap_camp.push(arr[i].coverage_min || 0)
      min.push(arr[i].nap_10 || 0)
      sensor.push(arr[i].humidity_average || 0)
      if (arr[i].nap_30 === 123456) enable = 0
    }
    i++
    acc--
  }

  const colours = [
    [0.1, '#1644a0'], [0.2, '#1644a0'], [0.3, '#1644a0'], [0.4, '#1644a0'], [0.5, '#1644a0'],
    [0.6, '#1644a0'], [0.7, '#1644a0'], [0.8, '#1644a0'], [0.9, '#1644a0'], [1, '#1644a0']
  ]

  if (enable === 1 && lastItem.humidity_average !== undefined) {
    charts.value.push(new SueloGauge(colours, Math.round(lastItem.humidity_average)))
    charts.value.push(new SueloLine(dates, max, cap_camp, min, sensor))
  } else {
    charts.value = [null, null]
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
  // Suscripciones con Pinia events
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
.suelo-container {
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
  .suelo-container {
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
