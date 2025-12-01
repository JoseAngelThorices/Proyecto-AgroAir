<template>
  <section class="filterbar evolution">

    <div class="select-area">
      <div class="select-area-header">{{ $t('Time range') }}</div>

      <el-alert
          v-if="errors.dates"
          :title="errors.dates"
          :closable="false"
          class="filterbar-error"
          type="error"
          show-icon></el-alert>

      <el-date-picker
          v-model="dateRange"
          :start-placeholder="$t('Start Date')"
          :end-placeholder="$t('End Date')"
          :shortcuts="pickerShortcuts"
          :disabled="realTime"
          :disabled-date="disabledDate"
          :format="settings.ELEMENT_DATE_FORMAT"
          :value-format="settings.ELEMENT_DATE_FORMAT"
          class="datetime-range"
          type="datetimerange">
      </el-date-picker>

      <div class="select-area-footer">
        <el-switch v-model="realTime"
                   :active-text="'Semana'"
                   class="realtime-switch"
                   @change="onRealTimeSwitch">
        </el-switch>
      </div>
    </div>

    <div id="farmland_nodes"
         class="select-area">
      <div class="select-area-header">{{ $t('Nodes in farmland') }}</div>

      <el-alert
          v-if="errors.nodes"
          :title="errors.nodes"
          :closable="false"
          class="filterbar-error"
          type="error"
          show-icon></el-alert>

      <ul class="select-area-list">
        <li v-for="(node, index) in selectedNodes"
            :key="index">
          <div v-html="nodeDisplay(node)">
          </div>
          <i class="icon icon-close"
             @click="deleteNode(index)"></i>
        </li>
      </ul>

      <ul class="select-area-footer">
        <li class="select-link"><a @click="clearNodes">{{ $t('Clear') }}</a></li>
        <li class="select-link"><a @click="selectAllNodes">{{ $t('All Nodes') }}</a></li>
        <li class="select-button">
          <el-select v-model="selectedNodes"
                     multiple
                     @change="setSensorTypes">
            <el-option v-for="node in nodes"
                       :key="node.code"
                       :label="node.name"
                       :value="node.code">
            </el-option>
          </el-select>
        </li>
      </ul>
    </div>

    <div class="select-area">
      <div class="select-area-header">{{ $t('Measures') }}</div>

      <el-alert
          v-if="errors.sensors"
          :title="errors.sensors"
          :closable="false"
          class="filterbar-error"
          type="error"
          show-icon></el-alert>

      <ul class="select-area-list">
        <li v-for="(sensor, index) in selectedSensors"
            :key="index">
          <div v-html="sensorDisplay(sensor)">
          </div>
          <i class="icon icon-close"
             @click="deleteSensor(index)"></i>
        </li>
      </ul>

      <ul class="select-area-footer">
        <li class="select-link"><a @click="clearSensors">{{ $t('Clear') }}</a></li>
        <li class="select-link"><a @click="selectAllSensors">{{ $t('All Sensors') }}</a></li>
        <li class="select-button">
          <el-select v-model="selectedSensors"
                     multiple>
            <el-option v-for="sensor in sensorTypes"
                       :key="sensor.sensor_type"
                       :label="sensor.sensor_type_name"
                       :value="sensor.sensor_type">
            </el-option>
          </el-select>
        </li>
      </ul>
    </div>

    <div class="buttons">
      <el-button id="clear_button"
                 @click="clearAll">{{ $t('Clear') }}</el-button>
      <el-button :icon="loading ? 'el-icon-loading' : 'el-icon-search'"
                 type="primary"
                 @click="filter">{{ $t('Show') }}</el-button>
    </div>
  </section>
</template>

<script setup>
import dayjs from 'dayjs'
import { ElAlert, ElButton, ElDatePicker, ElOption, ElSelect, ElSwitch } from 'element-plus'
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import settings from '../../globals'
import { useFarmlandsStore } from '../../stores/farmlands'

const INTERVAL_MS = 300000 // 5 minutes

const props = defineProps({
  type: {
    type: String,
    default: 'sensors'
  },
  initialNode: {
    type: String,
    default: null
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['onFilter', 'onRealTimeUpdate'])

const route = useRoute()
const farmlandsStore = useFarmlandsStore()
const { t } = useI18n()

const errors = ref({})
const dateRange = ref([])
const lastUpdate = ref(null)
const realTime = ref(false)
const realTimeInterval = ref(null)
const selectedNodes = ref([])
const selectedSensors = ref([])
const sensorTypes = ref([])

const disabledDate = (d) => dayjs(d).isAfter(dayjs())

const pickerShortcuts = [
  {
    text: 'Semana',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
      return [start, end]
    }
  },
  {
    text: '24 horas',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24)
      return [start, end]
    }
  }
]

const nodes = computed(() => {
  if (props.type === 'groups') {
    let aux = []
    const groups_id = []
    groups_id.push(parseInt(route.params.group))
    const groups = farmlandsStore.groups.filter(group => groups_id.indexOf(group.id) > -1)

    if (groups.length > 0) {
      const nodes_id = groups[0].nodes
      aux = farmlandsStore.nodes.filter(node => nodes_id.indexOf(node.id) > -1)
    }
    return aux
  }

  return farmlandsStore.nodes.filter(n => (
    props.type === 'climate'
      ? n.weather_station === true
      : n.weather_station === false
  ))
})

const initializeDateRange = () => {
  dateRange.value = [
    dayjs().subtract(
      settings.REAL_TIME_INTERVAL_HOURS,
      'hours'
    ).format(settings.MOMENT_DATE_FORMAT),
    dayjs().format(settings.MOMENT_DATE_FORMAT)
  ]
}

const setMeasure = (measure) => {
  const node = nodes.value.find(n => (
    n.sensors.find(s => s.sensor_type === measure) !== undefined
  ))
  if (node) {
    selectedNodes.value.push(node.code)
    setSensorTypes()
    selectedSensors.value.push(measure)
    filter()
  }
}

const collectRequestData = (lastUpdateValue = null) => {
  const requestNodes = []
  selectedNodes.value.forEach((nodeCode) => {
    let fromDate = null
    let toDate = null
    const nodeInfo = nodes.value.find(n => n.code === nodeCode)
    const nodeSensors = nodeInfo.sensors
      .filter(s => selectedSensors.value.indexOf(s.sensor_type) > -1)
      .map(s => s.id)
    if (realTime.value) {
      fromDate = lastUpdateValue || parseInt(dayjs().subtract(
        settings.REAL_TIME_INTERVAL_HOURS,
        'hours'
      ).format('X'), 10)
      toDate = fromDate + 604800
      lastUpdate.value = toDate
    } else {
      fromDate = parseInt(dayjs(dateRange.value[0], settings.MOMENT_DATE_FORMAT).format('X'), 10)
      toDate = parseInt(dayjs(dateRange.value[1], settings.MOMENT_DATE_FORMAT).format('X'), 10)
    }
    requestNodes.push({
      id: nodeCode,
      sensors: nodeSensors,
      from_date: fromDate,
      to_date: toDate
    })
  })
  return requestNodes
}

const filter = () => {
  const status = validateFilterbar()
  if (status.validated) {
    const requestNodes = collectRequestData()
    if (realTime.value) {
      realTimeInterval.value = setInterval(() => requestUpdate(), INTERVAL_MS)
    }
    emit('onFilter', requestNodes)
  } else {
    errors.value = status.errors
  }
}

const requestUpdate = () => {
  const requestNodes = collectRequestData(lastUpdate.value)
  emit('onRealTimeUpdate', requestNodes)
}

const validateFilterbar = () => {
  const status = {
    validated: true,
    errors: {}
  }
  if (selectedNodes.value.length === 0) {
    status.validated = false
    status.errors.nodes = t('Select at least one node from the farmland')
  }
  if (selectedSensors.value.length === 0) {
    status.validated = false
    status.errors.sensors = t('Select at least one sensor type')
  }
  if ((!dateRange.value || dateRange.value.length < 2) && !realTime.value) {
    status.validated = false
    status.errors.dates = t('Select a date range to visualize')
  }
  return status
}

const setSensorTypes = () => {
  if (selectedNodes.value.length > 0) {
    const nodesFiltered = nodes.value.filter(n => selectedNodes.value.indexOf(n.code) > -1)
    const sensors = nodesFiltered
      .reduce((prev, current) => prev.concat(current.sensors), [])
      .map((sensor) => {
        return {
          chart: sensor.chart,
          table: sensor.table,
          sensor_type: sensor.sensor_type,
          sensor_type_name: sensor.sensor_type_name,
          units: sensor.units
        }
      })
    sensorTypes.value = sensors.filter((obj, pos, arr) => (obj.chart || obj.table) && arr
      .map(mapObj => mapObj.sensor_type)
      .indexOf(obj.sensor_type) === pos)
  } else {
    sensorTypes.value = []
  }
  cleanSelectedSensors()
}

const cleanSelectedSensors = () => {
  const availableTypes = sensorTypes.value.map(s => s.sensor_type)
  const sensors = selectedSensors.value.filter(
    sensorType => availableTypes.indexOf(sensorType) > -1
  )
  selectedSensors.value = sensors
}

const deleteNode = (index) => {
  selectedNodes.value.splice(index, 1)
  setSensorTypes()
}

const deleteSensor = (index) => {
  selectedSensors.value.splice(index, 1)
}

const clearDates = () => {
  dateRange.value = []
  realTime.value = false
  onRealTimeSwitch(false)
}

const clearNodes = () => {
  selectedNodes.value = []
  setSensorTypes()
}

const clearSensors = () => {
  selectedSensors.value = []
}

const clearAll = () => {
  clearDates()
  clearNodes()
  clearSensors()
  initializeDateRange()
}

const selectAllNodes = () => {
  selectedNodes.value = nodes.value.map(n => n.code)
  setSensorTypes()
}

const selectAllSensors = () => {
  selectedSensors.value = sensorTypes.value.map(s => s.sensor_type)
}

const nodeDisplay = (code) => {
  const node = nodes.value.find(n => n.code === code)
  let html = ''
  if (node) {
    html += '<span>' + node.name + '</span>'
  }
  return html
}

const sensorDisplay = (code) => {
  const sensor = sensorTypes.value.find(s => s.sensor_type === code)
  let html = ''
  if (sensor) {
    html += '<i class="icon icon-' + code + '"></i>'
    html += '<span>' + sensor.sensor_type_name + '</span>'
  }
  return html
}

const onRealTimeSwitch = (value) => {
  if (value === false) {
    clearInterval(realTimeInterval.value)
  }
}

onMounted(() => {
  initializeDateRange()
  if (props.initialNode) {
    // When NODE selected
    if (nodes.value.find(n => n.code === props.initialNode)) {
      selectedNodes.value.push(props.initialNode)
      setSensorTypes()
      selectAllSensors()
      filter()
    }
  } else if (farmlandsStore.selectedMeasure) {
    // When MEASURE selected from KPIs
    setMeasure(farmlandsStore.selectedMeasure)
    farmlandsStore.setMeasure(null)
    filter()
  } else {
    selectAllNodes()
    selectAllSensors()
    filter()
  }
})

onBeforeUnmount(() => {
  clearInterval(realTimeInterval.value)
})
</script>

<style scoped>
/* ================= LAYOUT PRINCIPAL ================= */
.filterbar.evolution {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
  padding: 0;
}

/* ================= ÁREA DE SELECCIÓN ================= */
.select-area {
  background: #f9fafb;
  border-radius: 12px;
  padding: 20px;
  border: 2px solid #e5e7eb;
  transition: all 0.3s ease;
}

.select-area:hover {
  border-color: #2563eb;
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.1);
}

.select-area-header {
  font-size: 1.1em;
  font-weight: 600;
  color: #1e40af;
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 2px solid #e5e7eb;
}

/* ================= ALERTS ================= */
.filterbar-error {
  margin-bottom: 16px;
}

/* ================= DATE PICKER ================= */
.datetime-range {
  width: 100%;
}

.datetime-range :deep(.el-input__wrapper) {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

/* ================= SWITCH ================= */
.select-area-footer {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #e5e7eb;
  display: flex;
  justify-content: center;
}

.realtime-switch {
  --el-switch-on-color: #2563eb;
}

/* ================= LISTA DE SELECCIONADOS ================= */
.select-area-list {
  list-style: none;
  padding: 0;
  margin: 0 0 12px 0;
  min-height: 100px;
  max-height: 200px;
  overflow-y: auto;
  background: white;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.select-area-list li {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  border-bottom: 1px solid #f3f4f6;
  transition: background-color 0.2s ease;
}

.select-area-list li:last-child {
  border-bottom: none;
}

.select-area-list li:hover {
  background-color: #f9fafb;
}

.select-area-list .icon-close {
  cursor: pointer;
  color: #ef4444;
  font-size: 18px;
  transition: transform 0.2s ease;
}

.select-area-list .icon-close:hover {
  transform: scale(1.2);
  color: #dc2626;
}

/* ================= FOOTER CON ACCIONES ================= */
.select-area-footer {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  justify-content: space-between;
  margin: 0;
  padding: 0;
  list-style: none;
}

.select-link {
  margin: 0;
  padding: 0;
}

.select-link a {
  color: #2563eb;
  font-size: 0.9em;
  font-weight: 500;
  cursor: pointer;
  text-decoration: none;
  transition: color 0.2s ease;
}

.select-link a:hover {
  color: #1d4ed8;
  text-decoration: underline;
}

.select-button {
  flex: 1;
  min-width: 150px;
  margin: 0;
  padding: 0;
}

.select-button :deep(.el-select) {
  width: 100%;
}

.select-button :deep(.el-input__wrapper) {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

/* ================= BOTONES DE ACCIÓN ================= */
.buttons {
  grid-column: 1 / -1;
  display: flex;
  gap: 12px;
  justify-content: center;
  padding-top: 20px;
  border-top: 2px solid #e5e7eb;
}

.buttons .el-button {
  min-width: 120px;
  font-weight: 600;
  border-radius: 8px;
  padding: 12px 24px;
}

/* ================= RESPONSIVE ================= */
@media (max-width: 768px) {
  .filterbar.evolution {
    grid-template-columns: 1fr;
  }

  .select-area {
    padding: 16px;
  }

  .buttons {
    flex-direction: column;
  }

  .buttons .el-button {
    width: 100%;
  }
}
</style>
