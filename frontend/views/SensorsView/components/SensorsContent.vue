<template>
  <div class="sensors-content">
    <!-- ESTADO DE CARGA -->
    <LoadingState v-if="loading" text="Cargando datos..." />

    <!-- ESTADO DE ERROR -->
    <ErrorState v-else-if="error" title="Error al cargar los datos" message="Intenta cambiar el rango de fechas o actualizar." @retry="handleRetry" />

    <!-- SIN DATOS -->
    <ErrorState v-else-if="!hasCharts" title="Sin datos disponibles" message="No hay series para los tipos seleccionados." :show-retry="false" />

    <!-- GRÁFICOS -->
    <ResponsiveChartContainer
      v-else
      :charts="displayCharts"
      :charts-ready="chartsReady"
      :selected-sensor-type="props.selectedSensorType"
      :selected-zone="props.selectedZone"
      :comparison-zones="props.comparisonZones"
      @sensor-type-change="emit('sensor-type-change', $event)"
      @zone-change="emit('zone-change', $event)"
      @add-comparison-zone="emit('add-comparison-zone', $event)"
      @remove-comparison-zone="emit('remove-comparison-zone', $event)"
      @open-comparison-modal="emit('open-comparison-modal')"
    />
  </div>
</template>

<script setup>
// Este componente ahora es "dumb" (presentacional): recibe estado desde el padre
// para evitar acoplamiento directo a los composables. Ver refactor de SensorsView.
import { computed } from 'vue'

// Componentes UI
import ErrorState from '@/components/base/ErrorState.vue'
import LoadingState from '@/components/base/LoadingState.vue'
import ResponsiveChartContainer from '@/components/features/sensors/charts/ResponsiveChartContainer.vue'

// Props (recibidos desde el padre / orquestador)
const props = defineProps({
  loading: { type: Boolean, default: false },
  error: { type: [Object, Boolean], default: false },
  charts: { type: Array, default: () => [] },
  chartsReady: { type: Boolean, default: false },
  errorType: { type: String, default: null },
  errorMessage: { type: String, default: '' },
  selectedSensorType: { type: String, default: '' },
  selectedZone: { type: String, default: '' },
  comparisonZones: { type: Array, default: () => [] }
})

// Emits
const emit = defineEmits(['retry', 'sensor-type-change', 'zone-change', 'add-comparison-zone', 'remove-comparison-zone', 'open-comparison-modal'])

// Computed helpers localmente derivados de props
const loading = computed(() => !!props.loading)
const error = computed(() => !!props.error)
const displayCharts = computed(() => props.charts || [])
const hasCharts = computed(() => Array.isArray(displayCharts.value) && displayCharts.value.length > 0)
const chartsReady = computed(() => !!props.chartsReady)

// Handler de retry re-emite al padre
const handleRetry = () => emit('retry')
</script>

