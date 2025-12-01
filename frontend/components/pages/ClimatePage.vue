<template>
  <sidebar-page ref="sidebar">
    <template #sidebar>
      <farmland-display />
      <div class="filterbar-type">
        <div class="section-title">{{ $t('Climate') }}</div>
        <el-tabs type="card">
          <el-tab-pane :label="$t('Evolution')">
            <filterbar-evolution
              :initial-node="initialNode"
              :loading="loading"
              type="climate"
              @onFilter="requestEvolution"
              @onRealTimeUpdate="requestRealTimeUpdate"
            />
          </el-tab-pane>
          <el-tab-pane :label="$t('Comparative')">
            <filterbar-comparative
              :initial-node="initialNode"
              :loading="loading"
              type="climate"
              @onFilter="requestComparative"
            />
          </el-tab-pane>
        </el-tabs>
      </div>
    </template>

    <template #content>
      <div class="section-title">{{ $t('Climate') }}</div>

      <div v-if="noResults" class="kpi-no-results">
        <span v-if="noRequest">
          {{ $t('Select nodes and sensors to explore their data.') }}
        </span>
        <span v-else>
          {{ $t('There is no data to show with the selected settings.') }}
        </span>
      </div>

      <div v-for="(chart, index) in charts" :key="index" class="chart">
        <div class="chart-title">
          <i :class="['icon', 'icon-' + chart.code]"></i>
          <h1>{{ chart.title }}</h1>
        </div>
        <v-chart
          v-if="baseChart.state.chartsReady"
          :option="chart.options"
          :autoresize="true"
          :group="chart.group"
        />
      </div>

      <div v-if="tableData && tableData.length > 0" class="data-table">
        <div class="data-table-title">
          <i class="icon icon-data"></i>
          <h1>{{ $t('Raw Data') }}</h1>
          <div class="options">
            <el-button icon="el-icon-download" type="text" @click="onExport">
              {{ $t('Download data') }}
            </el-button>
          </div>
        </div>

        <data-table
          :table-data="tableData"
          :columns="tableSensors"
          :order-by="tableOrderBy"
        />
      </div>

      <!-- Modal de notificación (cámara) -->
      <notification-modal
        :show="showNotification"
        :type="notificationType"
        :title="notificationTitle"
        :message="notificationMessage"
        @close="closeNotification"
      />
    </template>
  </sidebar-page>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import NotificationModal from '../widgets/NotificationModal.vue'

// ⚠️ DEPRECATED: useBaseChart es legacy - se eliminará cuando esta página se refactorice
import { useBaseChart } from '../../composables/legacy/useBaseChart'

// ➜ Nuevo: store de eventos (Pinia) y exportación Excel (xlsx)
import { useEventsStore } from '../../stores/events'
import { useExcelExport } from '../../stores/useExcelExport'; // usa esta ruta según lo tienes ahora

// Instancias
const baseChart = useBaseChart()
const events = useEventsStore()
const { exportToExcel } = useExcelExport()

// Accesos al state del composable base para el template
const charts = computed(() => baseChart.state.charts)
const loading = computed(() => baseChart.state.loading)
const noRequest = computed(() => baseChart.state.noRequest)
const tableData = computed(() => baseChart.state.tableData)
const tableSensors = computed(() => baseChart.state.tableSensors)
const tableOrderBy = computed(() => baseChart.state.tableOrderBy)
const initialNode = computed(() => baseChart.state.initialNode)

const noResults = computed(() => !loading.value && charts.value.length === 0)

// Notificaciones (modal)
const showNotification = ref(false)
const notificationType = ref('info')
const notificationTitle = ref('')
const notificationMessage = ref('')

const showSuccessNotification = (data) => {
  const photoTypeText = data.photoType === 'evolution' ? 'cobertura vegetal' : 'contador'
  notificationType.value = 'success'
  notificationTitle.value = '¡Foto subida correctamente!'
  notificationMessage.value = `La foto de ${photoTypeText} se ha guardado exitosamente.`
  showNotification.value = true
}

const showErrorNotification = (data) => {
  const errorMessage =
    (data.error && data.error.response && data.error.response.data && data.error.response.data.detail) ||
    (data.error && data.error.message) ||
    'Ha ocurrido un error desconocido'
  notificationType.value = 'error'
  notificationTitle.value = 'Error al subir la foto'
  notificationMessage.value = `No se pudo guardar la foto desde la página de Clima: ${errorMessage}`
  showNotification.value = true
}

const handleCameraUploadEvent = (data) => {
  if (data?.success) showSuccessNotification(data)
  else showErrorNotification(data)
}

const closeNotification = () => (showNotification.value = false)

// Métodos del composable base
const { requestEvolution, requestComparative, requestRealTimeUpdate } = baseChart

// Exportación Excel (reemplaza <download-excel>)
const onExport = () => {
  exportToExcel({
    data: tableData.value,
    filename: 'climate.xlsx',
    sheetName: 'Data'
  })
}

// Suscripciones (Pinia events)
let stopCamera
onMounted(() => {
  stopCamera = events.on('camera-uploaded', handleCameraUploadEvent)
})

onUnmounted(() => {
  stopCamera && stopCamera()
})
</script>
