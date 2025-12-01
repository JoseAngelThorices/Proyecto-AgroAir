<template>
  <div class="sensors-view">
    <div class="sensors-view-content">
      <!-- ✅ Props planas, sin acceso a composables -->
      <SensorsHeader
        v-bind="stateComputed.header"
        @date-change="actions.handleDateChange"
        @period-change="actions.handlePeriodChange"
        @custom-date-change="actions.handleCustomDateChange"
        @filter-click="actions.handleFilterClick"
        @full-data-toggle="actions.handleFullDataToggle"
        @update:show="actions.handleCloseFilter"
        @update:selectedTypes="actions.handleUpdateSelectedTypes"
        @apply-filter="actions.handleApplyFilter"
        @close-filter="actions.handleCloseFilter"
      />

      <SensorsContent
        v-bind="stateComputed.content"
        @retry="actions.handleRetry"
        @sensor-type-change="actions.handleSensorTypeChange"
        @zone-change="actions.handleZoneChange"
        @add-comparison-zone="actions.handleAddComparisonZone"
        @remove-comparison-zone="actions.handleRemoveComparisonZone"
        @open-comparison-modal="actions.handleOpenComparisonModal"
      />

    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted } from 'vue'
import { useSensorsViewOrchestrator } from '../../composables/ui/useSensorsViewOrchestrator'
import {
  SensorsContent,
  SensorsHeader
} from './components'

// ✅ UN SOLO composable, interfaz limpia
const { state, actions, initialize, cleanup } = useSensorsViewOrchestrator()

// ✅ Derivar props agrupadas para cada hijo
const stateComputed = computed(() => ({
  header: {
    canSelectDates: state.value.canSelectDates,
    selectedDateRange: state.value.selectedDateRange,
    activeDay: state.value.activeDay,
    activeWeek: state.value.activeWeek,
    activeMonth: state.value.activeMonth,
    isCustomPeriod: state.value.isCustomPeriod,
    displayPremium: state.value.displayPremium,
    isStaff: state.value.isStaff,
    showFullDataComputed: state.value.showFullData,
    isLoadingFullDataComputed: state.value.isLoadingFullData,
    charts: state.value.charts,
    showFilter: state.value.showFilter,
    sensorTypeOptions: state.value.sensorTypeOptions,
    selectedTypesMap: state.value.selectedTypesMap
  },
  content: {
    loading: state.value.loading,
    error: state.value.error,
    charts: state.value.charts,
    chartsReady: state.value.chartsReady,
    errorType: state.value.errorType,
    errorMessage: state.value.errorMessage,
    selectedSensorType: state.value.selectedSensorType,
    selectedZone: state.value.selectedZone,
    comparisonZones: state.value.comparisonZones
  },
  filters: {
    showFilter: state.value.showFilter,
    sensorTypeOptions: state.value.sensorTypeOptions,
    selectedTypesMap: state.value.selectedTypesMap
  }
}))

// Lifecycle
let chartCleanup
onMounted(() => { chartCleanup = initialize() })
onBeforeUnmount(() => {
  if (chartCleanup) chartCleanup()
  cleanup()
})
</script>