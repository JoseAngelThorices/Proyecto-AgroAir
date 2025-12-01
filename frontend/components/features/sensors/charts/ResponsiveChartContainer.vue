<template>
  <div class="responsive-chart-container">
    <!-- Desktop Version (>768px) -->
    <DesktopChartView
      v-if="isDesktop"
      :charts="charts"
      :charts-ready="chartsReady"
    />

    <!-- Mobile Version (<768px) -->
    <MobileChartView
      v-else
      :charts="charts"
      :charts-ready="chartsReady"
      :selected-sensor-type="selectedSensorType"
      :selected-zone="selectedZone"
      :comparison-zones="comparisonZones"
      @sensor-type-change="handleSensorTypeChange"
      @zone-change="handleZoneChange"
      @add-comparison-zone="handleAddComparisonZone"
      @remove-comparison-zone="handleRemoveComparisonZone"
      @open-comparison-modal="handleOpenComparisonModal"
    />

    <!-- Comparison Modal -->
    <ComparisonModal
      v-if="showComparisonModal"
      :charts="charts"
      :charts-ready="chartsReady"
      :selected-sensor-type="selectedSensorType"
      :selected-zone="selectedZone"
      :comparison-zones="comparisonZones"
      @close="showComparisonModal = false"
    />
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref } from 'vue'
import ComparisonModal from './ResponsiveChartContainer/ComparisonModal.vue'
import DesktopChartView from './ResponsiveChartContainer/DesktopChartView.vue'
import MobileChartView from './ResponsiveChartContainer/MobileChartView.vue'

// Props
const props = defineProps({
  charts: { type: Array, default: () => [] },
  chartsReady: { type: Boolean, default: false },
  selectedSensorType: { type: String, default: '' },
  selectedZone: { type: String, default: '' },
  comparisonZones: { type: Array, default: () => [] }
})

// Emits
const emit = defineEmits([
  'sensor-type-change',
  'zone-change',
  'add-comparison-zone',
  'remove-comparison-zone',
  'open-comparison-modal'
])

// State
const isDesktop = ref(false)
const showComparisonModal = ref(false)

// Screen size detection
const checkScreenSize = () => {
  isDesktop.value = window.innerWidth >= 768
}

onMounted(() => {
  checkScreenSize()
  window.addEventListener('resize', checkScreenSize)
})

onUnmounted(() => {
  window.removeEventListener('resize', checkScreenSize)
})

// Handlers
const handleSensorTypeChange = (sensorType) => {
  emit('sensor-type-change', sensorType)
}

const handleZoneChange = (zone) => {
  emit('zone-change', zone)
}

const handleAddComparisonZone = (zone) => {
  emit('add-comparison-zone', zone)
}

const handleRemoveComparisonZone = (zone) => {
  emit('remove-comparison-zone', zone)
}

const handleOpenComparisonModal = () => {
  showComparisonModal.value = true
  emit('open-comparison-modal')
}
</script>
