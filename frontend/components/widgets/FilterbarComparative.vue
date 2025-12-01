<template>
  <section class="filterbar comparative">

    <div class="select-area">
      <div class="select-area-header">{{ $t('Time ranges') }}</div>

      <el-alert
          v-if="errors.dates"
          :title="errors.dates"
          :closable="false"
          class="filterbar-error"
          type="error"
          show-icon></el-alert>

      <div v-for="(range, index) in dateRanges"
           :key="index">
        <el-date-picker
            v-model="dateRanges[index]"
            :start-placeholder="$t('Start Date')"
            :end-placeholder="$t('End Date')"
            :shortcuts="pickerShortcuts"
            :disabled-date="disabledDate"
            :format="settings.ELEMENT_DATE_FORMAT"
            :value-format="settings.ELEMENT_DATE_FORMAT"
            class="datetime-range"
            type="datetimerange"
            @change="onDateChange($event, index)">
        </el-date-picker>
      </div>

      <ul class="select-area-footer">
        <li class="select-link"><a @click="clearDates">{{ $t('Clear') }}</a></li>
        <li class="select-button">
          <a class="select-button-link"
             @click="onAddDate">
            <i class="icon icon-plus"></i>
          </a>
        </li>
      </ul>
    </div>

    <div class="select-area">
      <div class="select-area-header">{{ $t('Node in farmland') }}</div>

      <el-alert
          v-if="errors.node"
          :title="errors.node"
          :closable="false"
          class="filterbar-error"
          type="error"
          show-icon></el-alert>

      <ul class="select-area-list">
        <li v-if="selectedNode">
          <div v-html="nodeDisplay(selectedNode)">
          </div>
          <i class="icon icon-close"
             @click="clearNodes"></i>
        </li>
      </ul>

      <ul class="select-area-footer">
        <li class="select-link"><a @click="clearNodes">{{ $t('Clear') }}</a></li>
        <li class="select-button">
          <el-select v-model="selectedNode"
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
      <el-button @click="clearAll">{{ $t('Clear') }}</el-button>
      <el-button :icon="loading ? 'el-icon-loading' : 'el-icon-search'"
                 type="primary"
                 @click="filter">{{ $t('Show') }}</el-button>
    </div>

  </section>
</template>

<script setup>
import dayjs from 'dayjs'
import { ElAlert, ElButton, ElDatePicker, ElOption, ElSelect } from 'element-plus'
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import settings from '../../globals'
import { useFarmlandsStore } from '../../stores/farmlands'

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

const emit = defineEmits(['onFilter'])

const route = useRoute()
const farmlandsStore = useFarmlandsStore()
const { t } = useI18n()

const errors = ref({})
const dateRanges = ref([])
const selectedNode = ref(null)
const selectedSensors = ref([])
const sensorTypes = ref([])

const disabledDate = (d) => dayjs(d).isAfter(dayjs())

const pickerShortcuts = [
  {
    text: t('Last week'),
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
      return [start, end]
    }
  },
  {
    text: t('Last 24 hours'),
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

const initializeDateRanges = () => {
  const limit1 = dayjs().subtract(
    settings.REAL_TIME_INTERVAL_HOURS,
    'hours'
  )
  const limit2 = dayjs().subtract(
    settings.REAL_TIME_INTERVAL_HOURS * 2,
    'hours'
  )
  dateRanges.value = [
    [
      limit1.format(settings.MOMENT_DATE_FORMAT),
      dayjs().format(settings.MOMENT_DATE_FORMAT)
    ],
    [
      limit2.format(settings.MOMENT_DATE_FORMAT),
      limit1.format(settings.MOMENT_DATE_FORMAT)
    ]
  ]
}

const filter = () => {
  const status = validateFilterbar()
  if (status.validated) {
    const requestDates = []
    const nodeInfo = nodes.value.find(n => n.code === selectedNode.value)
    const nodeSensors = nodeInfo.sensors
      .filter(s => selectedSensors.value.indexOf(s.sensor_type) > -1)
      .map(s => s.id)
    dateRanges.value.forEach((range) => {
      if (isValidDateRange(range)) {
        requestDates.push({
          id: selectedNode.value,
          sensors: nodeSensors,
          from_date: parseInt(dayjs(range[0], settings.MOMENT_DATE_FORMAT).format('X'), 10),
          to_date: parseInt(dayjs(range[1], settings.MOMENT_DATE_FORMAT).format('X'), 10)
        })
      }
    })
    emit('onFilter', requestDates)
  } else {
    errors.value = status.errors
  }
}

const validateFilterbar = () => {
  const status = {
    validated: true,
    errors: {}
  }
  if (!selectedNode.value) {
    status.validated = false
    status.errors.node = t('Select a node from the farmland')
  }
  if (selectedSensors.value.length === 0) {
    status.validated = false
    status.errors.sensors = t('Select at least one sensor type')
  }
  const validDates = dateRanges.value.filter(
    range => isValidDateRange(range)
  )
  if (validDates.length < 2) {
    status.validated = false
    status.errors.dates = t('Select at least two date ranges to compare')
  }
  return status
}

const isValidDateRange = (range) => {
  return range && (range.length === 2) && range[0] && range[1]
}

const setSensorTypes = () => {
  if (selectedNode.value) {
    const node = nodes.value.find(n => n.code === selectedNode.value)
    const sensors = node.sensors.map((sensor) => {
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

const onAddDate = () => {
  dateRanges.value.push([])
}

const onDateChange = (dates, index) => {
  if (dates) {
    const fromDate = dayjs(dates[0], settings.MOMENT_DATE_FORMAT)
    const toDate = dayjs(dates[1], settings.MOMENT_DATE_FORMAT)
    const duration = toDate.diff(fromDate, 'minutes')

    dateRanges.value.forEach((range, i) => {
      if ((i !== index) && range) {
        if (range[0]) {
          const end = dayjs(range[0], settings.MOMENT_DATE_FORMAT).add(duration, 'minutes')
          const now = dayjs()
          if (end.isAfter(now)) {
            const start = now.subtract(duration, 'minutes')
            dateRanges.value[i] = [
              start.format(settings.MOMENT_DATE_FORMAT),
              now.format(settings.MOMENT_DATE_FORMAT)
            ]
          } else {
            dateRanges.value[i] = [range[0], end.format(settings.MOMENT_DATE_FORMAT)]
          }
        } else if (range[1]) {
          const start = dayjs(range[1], settings.MOMENT_DATE_FORMAT).subtract(duration, 'minutes')
          dateRanges.value[i] = [start.format(settings.MOMENT_DATE_FORMAT), range[1]]
        }
      }
    })
  }
}

const deleteSensor = (index) => {
  selectedSensors.value.splice(index, 1)
}

const clearDates = () => {
  dateRanges.value = [[]]
}

const clearNodes = () => {
  selectedNode.value = null
  setSensorTypes()
}

const clearSensors = () => {
  selectedSensors.value = []
}

const clearAll = () => {
  clearDates()
  clearNodes()
  clearSensors()
  initializeDateRanges()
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

onMounted(() => {
  initializeDateRanges()
  if (props.initialNode) {
    // When NODE selected
    if (nodes.value.find(n => n.code === props.initialNode)) {
      selectedNode.value = props.initialNode
      setSensorTypes()
      selectAllSensors()
    }
  } else if (farmlandsStore.selectedMeasure) {
    // When MEASURE selected from KPIs
    farmlandsStore.setMeasure(null)
    filter()
  } else if (nodes.value.length > 0) {
    selectedNode.value = nodes.value[0].code
    setSensorTypes()
    selectAllSensors()
  }
})
</script>

<style scoped>
/* ================= LAYOUT PRINCIPAL ================= */
.filterbar.comparative {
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
  margin-bottom: 12px;
}

.datetime-range :deep(.el-input__wrapper) {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

/* ================= LISTA DE SELECCIONADOS ================= */
.select-area-list {
  list-style: none;
  padding: 0;
  margin: 0 0 12px 0;
  min-height: 80px;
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
  margin: 0;
  padding: 0;
}

.select-button-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  background: #2563eb;
  color: white;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  text-decoration: none;
}

.select-button-link:hover {
  background: #1d4ed8;
  transform: scale(1.05);
}

.select-button .icon-plus {
  font-size: 20px;
}

.select-button :deep(.el-select) {
  width: 100%;
  min-width: 150px;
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
  .filterbar.comparative {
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
