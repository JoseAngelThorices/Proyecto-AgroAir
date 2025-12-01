<template>
  <div class="table-responsive riego-container">
    <div class="section-header">
      <h2 class="section-title">
       {{ zoneName }}
      </h2>
    </div>

    <div v-if="display_charts">
      <v-chart
        v-if="!display_free && charts[1] && charts[1].options"
        :option="charts[1].options"
        :autoresize="true"
        class="riego-main-chart"
      />

      <!-- Gráficos de Eficiencia en Cartas -->
      <div v-if="display_gauge && !display_free" class="gauge-container">
        <div class="gauge-item" v-if="charts[0] && charts[0].options">
          <v-chart
            :option="charts[0].options"
            :autoresize="true"
            class="chart-container"
            
          />
        </div>
        
        <div class="gauge-item" v-if="charts[4] && charts[4].options">
          <v-chart
            :option="charts[4].options"
            :autoresize="true"
            class="chart-container"
            
          />
        </div>
      </div>

      <div v-if="display_free && (display_is_type_5 || display_is_type_3)">
        <p><strong> Superficie TOTAL:</strong> {{ superficie }} ha</p>
        <p><strong>Dotación {{ mes }}:</strong> {{ dotacion }} m3</p>
        <p><strong>Consumo  {{ mes }}:</strong> {{ consumo }} m3</p>
        <p><strong>Dotación consumida {{ mes }}:</strong> {{ consumida }} %</p>
        
        <!-- Gráfico de barras para fincas no premium -->
        <div v-if="charts[2] && charts[2].options">
          <!-- Diferenciar versión escritorio y móvil -->
          <template v-if="!isMobile">
            <v-chart
              :option="charts[2].options"
              :autoresize="true"
              :init-options="{width: 1005, height: 400}"
              style="width:1005px; height:400px; top:-40px;"
            />
          </template>
          <template v-else>
            <v-chart
              :option="charts[2].options"
              :autoresize="true"
              :init-options="{width: windowWidth - 60, height: 400}"
              :style="`width:${windowWidth - 60}px; height:400px; top:-20px;`"
            />
          </template>
        </div>
      </div>
    </div>

    <!-- Tabla (reemplazo de Vuetable) -->
    <div v-if="showTable">
      <div v-if="!data || data.length === 0" class="loading-state">
        <div class="loading-spinner">
          <div class="spinner"></div>
          <p class="loading-text">Cargando datos de riego...</p>
        </div>
      </div>
      <div v-else>
        <p><strong>Actualizado a:</strong> {{ formatDate(data[0].modified_on) }}</p>
        <div class="table-area">
          <div class="table-scroll">
            <!-- Mobile responsive table -->
            <div v-if="isMobile" class="mobile-table">
              <div class="mobile-header">
                <div class="col col-fecha">Día</div>
                <div class="col col-meteo">Meteo</div>
                <div class="col col-riego-min">Riego<br/>mínimo<br/>(min)</div>
                <div class="col col-sol">Sol</div>
                <div class="col col-riego-max">Riego<br/>máximo<br/>(min)</div>
              </div>

              <div
                v-for="(row, idx) in formattedTableData()"
                :key="idx"
                class="mobile-row"
                :class="{ total: row.zone === 0 }"
              >
                <div class="col col-fecha">{{ row.Fecha }}</div>
                <div class="col col-meteo">
                  <img v-if="row.Ecielo && row.Ecielo !== ' '" :src="row.Ecielo" alt="meteo" class="icon-ecielo"/>
                </div>
                <div class="col col-riego-min">{{ row.Tiempo_Int_AEMET }}</div>
                <div class="col col-sol">
                  <img v-if="row.Esoleado && row.Esoleado !== ' '" :src="row.Esoleado" alt="sol" class="icon-sol"/>
                </div>
                <div class="col col-riego-max">{{ row.Tiempo_Int_Despejado }}</div>
              </div>
            </div>

            <!-- Desktop/tablet: Element Plus table -->
            <div v-else>
              <el-table :data="paginatedData()" :height="currentType === 1 ? undefined : tableHeight" style="width: 100%;">
                <el-table-column prop="Fecha" label="Día" min-width="80" class-name="col-fecha" label-class-name="col-fecha-label">
                  <template #default="{ row }">
                    <span v-html="row.Fecha"></span>
                  </template>
                </el-table-column>
                <el-table-column prop="Ecielo" label="Meteo" min-width="70" class-name="col-ecielo" label-class-name="col-ecielo-label">
                  <template #default="{ row }">
                    <span v-if="row.Ecielo && typeof row.Ecielo === 'string' && row.Ecielo.startsWith('http')">
                      <img :src="row.Ecielo" alt="meteo" style="width:34px;height:34px;object-fit:contain"/>
                    </span>
                    <span v-else v-html="row.Ecielo"></span>
                  </template>
                </el-table-column>
                <el-table-column prop="Tiempo_Int_AEMET" label="Riego mínimo (min)" min-width="90">
                  <template #default="{ row }">
                    <span>{{ row.Tiempo_Int_AEMET }}</span>
                  </template>
                </el-table-column>
                <el-table-column prop="Esoleado" label="Sol" min-width="70" class-name="col-esoleado" label-class-name="col-esoleado-label">
                  <template #default="{ row }">
                    <span v-if="row.Esoleado && typeof row.Esoleado === 'string' && row.Esoleado.startsWith('http')">
                      <img :src="row.Esoleado" alt="sol" style="width:34px;height:34px;object-fit:contain"/>
                    </span>
                    <span v-else v-html="row.Esoleado"></span>
                  </template>
                </el-table-column>
                <el-table-column prop="Tiempo_Int_Despejado" label="Riego máximo (min)" min-width="100" class-name="col-max-riego" label-class-name="col-max-riego-label">
                  <template #default="{ row }">
                    <span>{{ row.Tiempo_Int_Despejado }}</span>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </div>
        </div>
        <div v-if="!isMobile && currentType !== 1" class="pagination-wrap" style="margin-top:12px;text-align:center">
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { BarChart, GaugeChart, LineChart } from 'echarts/charts'
import { DataZoomComponent, GridComponent, LegendComponent, TitleComponent, TooltipComponent } from 'echarts/components'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import _ from 'lodash-es'
import { computed, nextTick, onBeforeMount, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'

import { ElTable, ElTableColumn } from 'element-plus'
import VChart from 'vue-echarts'

import DataService from '../../../services/farmlands'
import { useFarmlandsStore } from '../../../stores/farmlands'
import {
  Riego2Gauge,
  Riego4Gauge,
  RiegoBar, RiegoBar2, RiegoBar3,
  RiegoGauge
} from '../../charts'
// 🔁 Migración: usar store de eventos (Pinia)
import { useEventsStore } from '../../../stores/events'

// Registrar componentes ECharts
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
const charts = ref([null, null, null, null, null])
const data = ref([])
const groupName = ref('group')
const zoneName = ref('')
const display_charts = ref(true)
const display_gauge = ref(true)
const display_free = ref(true)
const display_is_type_5 = ref(false)
const display_is_type_3 = ref(false)
const hasIrrigationSensors = ref(true)
const hasIndicatorData = ref(true)
const showTable = ref(false)
const fields = ref([
  { name: 'Fecha', title: 'Día', titleClass: 'text-center', dataClass: 'text-center' },
  { name: 'Ecielo', title: 'Meteo', titleClass: 'text-center', dataClass: 'text-center' },
  { name: 'Tiempo_Int_AEMET', title: 'Riego<br/>minutos', titleClass: 'text-center', dataClass: 'text-center' },
  { name: 'Esoleado', title: 'Sol', titleClass: 'text-center', dataClass: 'text-center' },
  { name: 'Tiempo_Int_Despejado', title: 'Riego<br/>máximo<br/>minutos', titleClass: 'text-center', dataClass: 'text-center' }
])
const perPage = ref(10)
const tableHeight = ref('400px')
const sortOrder = ref([{ field: 'date', direction: 'asc' }])
const initialZone = ref(null)
const superficie = ref(0)
const dotacion = ref(0)
const consumo = ref(0)
const consumida = ref(0)
const mes = ref('')
const isMobile = ref(false)
const windowWidth = ref(1005)
const currentPage = ref(1)
const currentType = ref(null)

// Watch
watch(data, () => { currentPage.value = 1 })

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

let stopHasIndicator, stopIndicators, stopChange
onMounted(() => {
  // Detectar si es móvil y el ancho
  isMobile.value = window.innerWidth <= 768
  windowWidth.value = window.innerWidth
  const onResize = () => {
    isMobile.value = window.innerWidth <= 768
    windowWidth.value = window.innerWidth
  }
  window.addEventListener('resize', onResize)

  // Verificar sensores de riego
  checkForIrrigationSensors()

  // Cargar datos de riego solo para premium (tabla de recomendaciones)
  if (farmland.value && farmland.value.premium) {
    DataService.getFarmlandIrrigation(farmland.value.code, initialZone.value)
      .then((response) => {
        data.value = response.data
        showTable.value = data.value.length > 0
      })
      .catch(() => { showTable.value = false })
  }

  // Suscripciones con Pinia events
  stopHasIndicator = events.on('hasIndicatorData', (hasData) => {
    hasIndicatorData.value = hasData
  })

  stopIndicators = events.on('indicators', (dataPayload) => {
    const defaultType = (farmland.value && farmland.value.premium) ? 1 : 5
    showCharts(defaultType, dataPayload)
  })

  stopChange = events.on('change', (payload) => {
    if (payload && typeof payload === 'object') {
      showCharts(payload.type, payload.data)
    }
  })

  // Guardar y limpiar el listener de resize al desmontar
  onUnmounted(() => window.removeEventListener('resize', onResize))
})

onUnmounted(() => {
  stopHasIndicator && stopHasIndicator()
  stopIndicators && stopIndicators()
  stopChange && stopChange()
})

// Methods
const formatDate = (fecha) => {
  if (!fecha) return ''
  const date = new Date(fecha)
  const formattedDate = date.toLocaleDateString()
  const formattedTime = date.toLocaleTimeString()
  return `${formattedDate} ${formattedTime}`
}

const showCharts = (type, dataParam) => {
  currentType.value = type
  let chartData = dataParam || []

  // Sin datos
  if (!chartData || chartData.length === 0) {
    if (type !== 1) display_charts.value = false
    return
  }

  // Reco (tabla)
  if (type === 1) {
    showTable.value = data.value.length > 0
    display_charts.value = false
    return
  }

  // Otros tipos => gráficos
  showTable.value = false
  display_charts.value = true

  // Flags
  display_gauge.value = true
  display_free.value = !(farmland.value && farmland.value.premium)
  display_is_type_5.value = (type === 5)
  display_is_type_3.value = (type === 3)

  // Agregados
  let i = chartData.length
  let acc
  let ETc_RIA_daily = 0
  let irrigation_applied_recommended_daily = 0
  let irrigation_applied = 0
  let real_flow_daily = 0
  let irrigation_efficiency_m = 0
  let irrigation_monthly = 0
  let spraying_community = 0
  let volume_community = 0

  let irrigation_limit = chartData.length > 0 ? chartData[chartData.length - 1].irrigation_limit : 0
  let irrigation_limit_total = chartData.length > 0 ? chartData[chartData.length - 1].irrigation_limit_total : 0

  const yesterdayDayNumber = new Date(Date.now() - 24 * 60 * 60 * 1000).getDate()
  
  if (type === 2) {
    // Últimos 7 días
    i -= 1
    acc = chartData.length > 7 ? 7 : chartData.length
    while (acc > 0) {
      ETc_RIA_daily += chartData[i].ETc_RIA_daily || 0
      irrigation_applied_recommended_daily += chartData[i].irrigation_applied_recommended_daily || 0
      irrigation_applied += chartData[i].irrigation_applied || 0
      real_flow_daily += chartData[i].real_flow_daily || 0
      irrigation_efficiency_m += chartData[i].irrigation_efficiency || 0
      spraying_community += chartData[i].spraying_community || 0
      volume_community += chartData[i].volume_community || 0
      i--; acc--
    }
    irrigation_efficiency_m = Math.round(irrigation_efficiency_m / 7)
  } else if (type === 3) {
    // Año
    let last_irrigation_limit = 0
    i -= 1
    acc = chartData.length
    irrigation_limit = 0
    while (i >= 0) {
      ETc_RIA_daily += chartData[i].ETc_RIA_daily || 0
      irrigation_applied_recommended_daily += chartData[i].irrigation_applied_recommended_daily || 0
      irrigation_applied += chartData[i].irrigation_applied || 0
      real_flow_daily += chartData[i].real_flow_daily || 0
      irrigation_efficiency_m += chartData[i].irrigation_efficiency || 0
      spraying_community += chartData[i].spraying_community || 0
      volume_community += chartData[i].volume_community || 0
      if (chartData[i].irrigation_limit !== last_irrigation_limit) {
        irrigation_limit += chartData[i].irrigation_limit || 0
        last_irrigation_limit = chartData[i].irrigation_limit || 0
      }
      i--
    }
    irrigation_efficiency_m = Math.round(irrigation_efficiency_m / Math.max(1, acc))
  } else if (type === 4) {
    // Ayer (sin gauges)
    display_gauge.value = false
    i -= 1
    acc = chartData.length > 1 ? 1 : chartData.length
    while (acc > 0) {
      ETc_RIA_daily += chartData[i].ETc_RIA_daily || 0
      irrigation_applied_recommended_daily += chartData[i].irrigation_applied_recommended_daily || 0
      irrigation_applied += chartData[i].irrigation_applied || 0
      real_flow_daily += chartData[i].real_flow_daily || 0
      irrigation_efficiency_m += chartData[i].irrigation_efficiency || 0
      spraying_community += chartData[i].spraying_community || 0
      volume_community += chartData[i].volume_community || 0
      i--; acc--
    }
  } else if (type === 5) {
    // Mes en curso (hasta ayer)
    acc = chartData.length > yesterdayDayNumber ? yesterdayDayNumber : chartData.length
    i -= 1
    while (acc > 0) {
      ETc_RIA_daily += chartData[i].ETc_RIA_daily || 0
      irrigation_applied_recommended_daily += chartData[i].irrigation_applied_recommended_daily || 0
      irrigation_applied += chartData[i].irrigation_applied || 0
      real_flow_daily += chartData[i].real_flow_daily || 0
      irrigation_efficiency_m += chartData[i].irrigation_efficiency || 0
      spraying_community += chartData[i].spraying_community || 0
      volume_community += chartData[i].volume_community || 0
      irrigation_monthly += chartData[i].irrigation_applied || 0
      i--; acc--
    }
    irrigation_efficiency_m = Math.round(irrigation_efficiency_m / Math.max(1, yesterdayDayNumber))
  }

  // Indicadores
  const zonesValue = zones.value || []
  let zone = zonesValue.find(z => z.id === Number(route.params.zone)) || {}
  const superficieCalc = Math.round((zone.community_area || 0) * 100) / 100

  const irrigation_efficiency = Math.min(100, Math.round((ETc_RIA_daily / Math.max(1, irrigation_applied)) * 100))
  const irrigation_agroair   = Math.min(100, Math.round((ETc_RIA_daily / Math.max(1, irrigation_applied_recommended_daily)) * 100))
  const lost_water           = 100 - irrigation_efficiency

  superficie.value = superficieCalc
  dotacion.value   = Math.round(superficie.value * (display_is_type_5.value ? irrigation_limit : irrigation_limit_total))
  consumo.value    = Math.round(volume_community)
  consumida.value  = Math.round((consumo.value / Math.max(1, dotacion.value)) * 100)

  // Mes/año en textos
  if (display_is_type_5.value) {
    const monthNames = ['ENERO', 'FEBRERO', 'MARZO', 'ABRIL', 'MAYO', 'JUNIO', 'JULIO', 'AGOSTO', 'SEPTIEMBRE', 'OCTUBRE', 'NOVIEMBRE', 'DICIEMBRE']
    const d = new Date(Date.now() - 24 * 60 * 60 * 1000)
    mes.value = monthNames[d.getMonth()]
  } else {
    const d = new Date(Date.now() - 24 * 60 * 60 * 1000)
    mes.value = '' + d.getFullYear()
  }

  // ==== Construcción de charts ====
  if (charts.value && Array.isArray(charts.value)) charts.value.splice(0, charts.value.length)
  else charts.value = []

  nextTick(() => {
    // 0: Gauge eficiencia parcela
    if (display_gauge.value) charts.value[0] = new RiegoGauge(irrigation_efficiency)

    // 1: Barras (o mensual con límite)
    if (type !== 5) {
      charts.value[1] = new RiegoBar(
        Math.round(ETc_RIA_daily),
        Math.round(irrigation_applied_recommended_daily),
        Math.round(irrigation_applied)
      )
    } else {
      charts.value[1] = new RiegoBar2(
        Math.round(ETc_RIA_daily),
        Math.round(irrigation_applied_recommended_daily),
        Math.round(irrigation_applied),
        irrigation_limit
      )
    }

    // 3: Agua perdida
    charts.value[3] = new Riego2Gauge(lost_water)

    // 4: Gauge eficiencia recomendada
    if (display_gauge.value) charts.value[4] = new Riego4Gauge(irrigation_agroair)

    // 2: Dotación vs Consumo/ha (modo free)
    const consumoPorHa = Math.round(consumo.value / Math.max(1, superficie.value))
    charts.value[2] = new RiegoBar3(
      display_is_type_5.value ? irrigation_limit : irrigation_limit_total,
      consumoPorHa
    )
  })
}

const handlePageChange = (page) => { currentPage.value = page }

// Build formatted table data
const formattedTableData = () => {
  const dayOfWeek = ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb']
  const formatted = []
  let total_Tiempo_Int_AEMET = 0
  let total_Tiempo_Int_Despejado = 0
  const actualDow = new Date().getDay()
  let counter = 0

  const calculateSum = (timeString) => {
    if (!timeString) return 0
    return timeString
      .split('+')
      .map(item => parseInt(item.replace(/\s/g, ''), 10) || 0)
      .reduce((sum, value) => sum + value, 0)
  }

  if (!data.value || !Array.isArray(data.value)) return []

  data.value.forEach((row) => {
    const date = new Date(row.Fecha)
    const dayOfWeekName = dayOfWeek[date.getDay()]
    const dayNumber = date.getDate()

    const url = `https://agroairplatform.es/media/aemet/${row.Ecielo}.png`
    const urlSoleado = 'https://agroairplatform.es/media/aemet/11.png'

    const tiempoAEMET = calculateSum(row.Tiempo_Int_AEMET_Final)
    const tiempoDespejado = calculateSum(row.Tiempo_Int_Despejado_Final)

    total_Tiempo_Int_AEMET += tiempoAEMET
    total_Tiempo_Int_Despejado += tiempoDespejado

    formatted.push({
      zone: row.zone,
      Fecha: `${dayOfWeekName} ${dayNumber}`,
      Ecielo: url,
      Esoleado: urlSoleado,
      Tiempo_Ext_AEMET: row.Tiempo_Ext_AEMET_Final,
      Tiempo_Ext_Despejado: row.Tiempo_Ext_Despejado_Final,
      Tiempo_Int_AEMET: tiempoAEMET,
      Tiempo_Int_Despejado: tiempoDespejado
    })
    counter++
  })

  formatted.push({
    zone: 0,
    Fecha: `Total ${data.value.length} días`,
    Ecielo: ' ',
    Esoleado: ' ',
    Tiempo_Ext_AEMET: ' ',
    Tiempo_Ext_Despejado: ' ',
    Tiempo_Int_AEMET: total_Tiempo_Int_AEMET,
    Tiempo_Int_Despejado: total_Tiempo_Int_Despejado
  })

  return formatted
}

const paginatedData = () => {
  const formatted = formattedTableData()
  if (currentType.value === 1) return formatted
  const local = (sortOrder.value && sortOrder.value.length)
    ? _.orderBy(
        formatted,
        [sortOrder.value[0].sortField || sortOrder.value[0].field],
        [sortOrder.value[0].direction || 'asc']
      )
    : formatted

  const from = (currentPage.value - 1) * perPage.value
  const to = from + perPage.value
  return _.slice(local, from, to)
}

const totalItems = () => formattedTableData().length

// Verificar sensores de riego en nodos
const checkForIrrigationSensors = () => {
  DataService.getFarmlandNodes(farmland.value.code)
    .then((response) => {
      const nodes = response.data
      const hasIrrigationSensorsFound = nodes.some(node =>
        node.sensors && node.sensors.some(sensor =>
          sensor.sensor_type === 'irrigation' ||
          sensor.sensor_type === 'spraying-irrigation' ||
          sensor.sensor_type === 'irrigation-community'
        )
      )
      hasIrrigationSensors.value = hasIrrigationSensorsFound
      if (!hasIrrigationSensorsFound) display_charts.value = false
    })
    .catch(() => {
      hasIrrigationSensors.value = false
      display_charts.value = false
    })
}

// Helpers
const shouldUseMobileTable = () => isMobile.value && showTable.value
const showHelpModal = () => {}
</script>