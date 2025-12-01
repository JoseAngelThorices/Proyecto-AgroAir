<template>
  <div class="sensors-header">
    <TimeNavigation
      :active-day="activeDay"
      :active-week="activeWeek"
      :active-month="activeMonth"
      :is-custom-period="isCustomPeriod"
      :display-premium="displayPremium"
      :is-staff="isStaff"
      :show-full-data-computed="showFullDataComputed"
      :is-loading-full-data-computed="isLoadingFullDataComputed"
      @period-change="$emit('period-change', $event)"
      @filter-click="$emit('filter-click')"
      @full-data-toggle="$emit('full-data-toggle', $event)"
      @custom-date-change="$emit('custom-date-change', $event)"
    />

    <SensorFilterModal
      :show="showFilter"
      :sensor-type-options="sensorTypeOptions"
      :selected-types="selectedTypesMap"
      @update:show="$emit('update:show', $event)"
      @update:selected-types="$emit('update:selectedTypes', $event)"
      @apply-filter="$emit('apply-filter')"
      @close-filter="$emit('close-filter')"
    />
  </div>
</template>

<script setup>
import { SensorFilterModal, TimeNavigation } from '@/components/features/sensors';

defineProps({
  activeDay: { type: Boolean, default: false },
  activeWeek: { type: Boolean, default: false },
  activeMonth: { type: Boolean, default: false },
  isCustomPeriod: { type: Boolean, default: false },
  displayPremium: { type: String, default: 'block' },
  isStaff: { type: Boolean, default: false },
  showFullDataComputed: { type: Boolean, default: false },
  isLoadingFullDataComputed: { type: Boolean, default: false },
  showFilter: { type: Boolean, default: false },
  sensorTypeOptions: { type: Array, default: () => [] },
  selectedTypesMap: { type: Object, default: () => ({}) }
})

defineEmits(['period-change', 'filter-click', 'full-data-toggle', 'custom-date-change', 'update:show', 'update:selectedTypes', 'apply-filter', 'close-filter'])
</script>