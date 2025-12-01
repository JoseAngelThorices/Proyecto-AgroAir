<template>
  <div class="groups-page">
    <!-- HEADER CON TÍTULO Y TABS -->
    <div class="groups-header">
      <div class="header-content">
        <h1 class="page-title">{{ $t('Sensors') }} - Grupo</h1>
        <el-tabs v-model="activeTab" class="filter-tabs">
          <el-tab-pane :label="$t('Evolution')" name="evolution" />
          <el-tab-pane :label="$t('Comparative')" name="comparative" />
        </el-tabs>
      </div>
    </div>

    <!-- ÁREA DE FILTROS -->
    <div class="filters-section">
      <div v-if="loadingFarmland" class="debug-info">
        <p>🔄 Cargando datos de la finca...</p>
      </div>
      <div v-else class="debug-info">
        <p>📊 Nodos disponibles: {{ debugInfo.nodesCount }}</p>
        <p>📦 Grupos disponibles: {{ debugInfo.groupsCount }}</p>
        <p>🔗 Farmland: {{ debugInfo.farmlandCode }}</p>
        <p>🏷️ Group ID: {{ debugInfo.groupId || 'No especificado' }}</p>
      </div>

      <filterbar-evolution
        v-show="activeTab === 'evolution'"
        :initial-node="initialNode"
        :loading="loading"
        type="groups"
        @onFilter="requestEvolution"
        @onRealTimeUpdate="requestRealTimeUpdate"
      />

      <filterbar-comparative
        v-show="activeTab === 'comparative'"
        :initial-node="initialNode"
        :loading="loading"
        type="groups"
        @onFilter="requestComparative"
      />
    </div>

    <!-- ESTADOS DE CARGA -->
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner">
        <div class="spinner"></div>
        <p class="loading-text">{{ $t('Loading data.') }}</p>
      </div>
    </div>

    <div v-else-if="noResults" class="no-data-state">
      <div class="no-data-content">
        <div class="no-data-icon">📊</div>
        <div class="no-data-text">
          <h3 v-if="noRequest">{{ $t('Select nodes and sensors to explore their data.') }}</h3>
          <h3 v-else>{{ $t('There is no data to show with the selected settings.') }}</h3>
        </div>
      </div>
    </div>

    <!-- GRÁFICOS -->
    <div v-else class="charts-container">
      <div v-for="(chart, index) of charts" :key="index" class="chart-card">
        <div class="chart-header">
          <div class="chart-icon-title">
            <i :class="['icon', 'icon-' + chart.code]"></i>
            <h2 class="chart-title">{{ chart.title }}</h2>
          </div>
        </div>
        <div class="chart-content">
          <v-chart
            v-if="baseChart.state.chartsReady"
            :option="chart.options"
            :autoresize="true"
            :group="chart.group"
            class="modern-chart"
          />
        </div>
      </div>
    </div>

    <!-- TABLA DE DATOS -->
    <div v-if="tableData && tableData.length > 0" class="data-table-section">
      <div class="data-table-header">
        <div class="table-title">
          <i class="icon icon-data"></i>
          <h2>{{ $t('Raw Data') }}</h2>
        </div>
        <!-- Exportación XLSX -->
        <el-button icon="el-icon-download" type="primary" @click="onExport">
          {{ $t('Download data') }}
        </el-button>
      </div>

      <data-table
        :table-data="tableData"
        :columns="tableSensors"
        :order-by="tableOrderBy"
      />
    </div>

    <!-- Notificación cámara -->
    <notification-modal
      :show="showNotification"
      :type="notificationType"
      :title="notificationTitle"
      :message="notificationMessage"
      @close="closeNotification"
    />
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import NotificationModal from '../widgets/NotificationModal.vue'

// ⚠️ DEPRECATED: useBaseChart es legacy - se eliminará cuando esta página se refactorice
import { useBaseChart } from '../../composables/legacy/useBaseChart'

// Servicios / stores
import DataService from '../../services/farmlands'
import { useFarmlandsStore } from '../../stores/farmlands'

// ➤ Nuevo: Pinia event store + export XLSX + Swal (para prueba visual)
import { useSwal } from '../../composables/useSwal'; // ← Swal composable
import { useEventsStore } from '../../stores/events'
import { useExcelExport } from '../../stores/useExcelExport'

// Instancias
const route = useRoute()
const farmlandsStore = useFarmlandsStore()
const baseChart = useBaseChart()
const events = useEventsStore()
const { exportToExcel } = useExcelExport()
const { showSuccess } = useSwal() // ✔️ PRUEBA visual SweetAlert2

// Estado UI
const activeTab = ref('evolution')
const loadingFarmland = ref(true)

// State del composable
const charts = computed(() => baseChart.state.charts)
const loading = computed(() => baseChart.state.loading || loadingFarmland.value)
const noRequest = computed(() => baseChart.state.noRequest)
const tableData = computed(() => baseChart.state.tableData)
const tableSensors = computed(() => baseChart.state.tableSensors)
const tableOrderBy = computed(() => baseChart.state.tableOrderBy)
const initialNode = computed(() => baseChart.state.initialNode)
const noResults = computed(() => !loading.value && charts.value.length === 0)

// Debug info
const debugInfo = computed(() => ({
  farmlandCode: route.params.farmland,
  groupId: route.params.group,
  nodesCount: farmlandsStore.nodes?.length || 0,
  groupsCount: farmlandsStore.groups?.length || 0,
  hasGroups: (farmlandsStore.groups?.length || 0) > 0,
  groups: farmlandsStore.groups
}))

// Notificaciones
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
    (data?.error?.response?.data?.detail) ||
    (data?.error?.message) ||
    'Ha ocurrido un error desconocido'
  notificationType.value = 'error'
  notificationTitle.value = 'Error al subir la foto'
  notificationMessage.value = `No se pudo guardar la foto desde la página de Grupos: ${errorMessage}`
  showNotification.value = true
}

const handleCameraUploadEvent = (data) => {
  if (data?.success) showSuccessNotification(data)
  else showErrorNotification(data)
}

const closeNotification = () => (showNotification.value = false)

// Export XLSX
const onExport = () => {
  const rows = Array.isArray(tableData.value) ? tableData.value : []
  exportToExcel({
    data: rows,
    filename: 'groups.xlsx',
    sheetName: 'Data'
  })
}

// Cargar datos
const loadFarmlandData = async () => {
  try {
    loadingFarmland.value = true
    const farmlandCode = route.params.farmland
    if (!farmlandCode) return
    await DataService.fetchFarmland(farmlandCode)
  } catch (error) {
    console.error('❌ Error cargando farmland:', error)
  } finally {
    loadingFarmland.value = false
  }
}

// Lifecycle
let stopCamera
onMounted(async () => {
  // ✔️ PRUEBA VISUAL SWEETALERT2 (solo 1 vez por sesión). Borra si no lo quieres.
  if (!sessionStorage.getItem('swalTestShown')) {
    showSuccess('SweetAlert2 funcionando correctamente 🎉', 'Comprobación')
    sessionStorage.setItem('swalTestShown', '1')
  }

  stopCamera = events.on('camera-uploaded', handleCameraUploadEvent)
  await loadFarmlandData()
})

onUnmounted(() => {
  stopCamera && stopCamera()
})

// Exponer baseChart methods
const { requestEvolution, requestComparative, requestRealTimeUpdate } = baseChart
</script>



<style scoped>
/* ================= LAYOUT PRINCIPAL ================= */
.groups-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
}

/* ================= HEADER ================= */
.groups-header {
  background: white;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
}

.page-title {
  font-size: 2em;
  font-weight: 700;
  color: #1e40af;
  margin: 0;
  letter-spacing: 0.02em;
}

.filter-tabs {
  flex: 1;
  max-width: 400px;
}

.filter-tabs :deep(.el-tabs__header) {
  margin: 0;
  border-bottom: 2px solid #e5e7eb;
}

.filter-tabs :deep(.el-tabs__item) {
  font-size: 1.1em;
  font-weight: 600;
  padding: 12px 24px;
  color: #6b7280;
}

.filter-tabs :deep(.el-tabs__item.is-active) {
  color: #2563eb;
}

.filter-tabs :deep(.el-tabs__active-bar) {
  background-color: #2563eb;
  height: 3px;
}

/* ================= SECCIÓN DE FILTROS ================= */
.filters-section {
  background: white;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.debug-info {
  background: #fef3c7;
  border: 2px solid #f59e0b;
  border-radius: 8px;
  padding: 12px 16px;
  margin-bottom: 16px;
  font-family: 'Courier New', monospace;
  font-size: 0.9em;
}

.debug-info p {
  margin: 4px 0;
  color: #92400e;
}

/* ================= ESTADOS DE CARGA ================= */
.loading-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.loading-spinner {
  text-align: center;
}

.spinner {
  width: 60px;
  height: 60px;
  border: 4px solid #e5e7eb;
  border-top-color: #2563eb;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-text {
  font-size: 1.2em;
  color: #6b7280;
  font-weight: 500;
}

.no-data-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.no-data-content {
  text-align: center;
  padding: 40px;
}

.no-data-icon {
  font-size: 80px;
  margin-bottom: 20px;
  opacity: 0.5;
}

.no-data-text h3 {
  font-size: 1.5em;
  color: #374151;
  font-weight: 600;
  margin: 0;
}

/* ================= CONTENEDOR DE GRÁFICOS ================= */
.charts-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(600px, 1fr));
  gap: 24px;
  margin-bottom: 24px;
}

.chart-card {
  background: white;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.chart-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
}

.chart-header {
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  padding: 20px 24px;
  color: white;
}

.chart-icon-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.chart-icon-title .icon {
  font-size: 24px;
}

.chart-title {
  font-size: 1.4em;
  font-weight: 600;
  margin: 0;
  color: white;
}

.chart-content {
  padding: 24px;
  background: white;
}

.modern-chart {
  width: 100%;
  height: 400px;
}

/* ================= TABLA DE DATOS ================= */
.data-table-section {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.data-table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 2px solid #e5e7eb;
}

.table-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.table-title .icon {
  font-size: 24px;
  color: #2563eb;
}

.table-title h2 {
  font-size: 1.5em;
  font-weight: 600;
  color: #1e40af;
  margin: 0;
}

/* ================= RESPONSIVE ================= */
@media (max-width: 768px) {
  .groups-page {
    padding: 12px;
  }

  .header-content {
    flex-direction: column;
    align-items: stretch;
  }

  .page-title {
    font-size: 1.5em;
    text-align: center;
  }

  .filter-tabs {
    max-width: 100%;
  }

  .charts-container {
    grid-template-columns: 1fr;
  }

  .modern-chart {
    height: 300px;
  }

  .data-table-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
}

@media (max-width: 480px) {
  .groups-header,
  .filters-section,
  .chart-card,
  .data-table-section {
    border-radius: 12px;
    padding: 16px;
  }

  .page-title {
    font-size: 1.3em;
  }

  .chart-title {
    font-size: 1.2em;
  }

  .modern-chart {
    height: 250px;
  }
}
</style>
