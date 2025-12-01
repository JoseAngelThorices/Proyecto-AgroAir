<template>
  <div class="time-navigation-wrapper">
    <!-- Fila 1: Botones de período -->
    <div class="time-navigation-header">
      <div v-if="displayPremium !== 'none'" class="nav-button" @click="onPeriodClick(1)">
        <button :class="{ active: activeDay && !isCustomPeriod }" class="time-nav-btn">24 horas</button>
      </div>
      <div class="nav-button" @click="onPeriodClick(2)">
        <button :class="{ active: activeWeek && !isCustomPeriod }" class="time-nav-btn">7 días</button>
      </div>
      <div v-if="displayPremium !== 'none'" class="nav-button" @click="onPeriodClick(3)">
        <button :class="{ active: activeMonth && !isCustomPeriod }" class="time-nav-btn">30 días</button>
      </div>

      <div class="nav-button filter-button-container">
        <button class="time-nav-btn filter-btn" @click="onFilterClick">Filtrar</button>
      </div>
    </div>

    <!-- Fila 2: Date Picker + Switch (solo para staff) -->
    <div v-if="isStaff" class="staff-controls">
      <!-- ✅ Date Picker personalizado -->
      <CustomDatePicker
        v-model="customDateRange"
        :is-staff="isStaff"
        @apply-custom-date="onApplyCustomDate"
      />

      <!-- ✅ Switch de datos filtrados/brutos -->
      <div class="full-data-switch-container">
        <el-switch
          :model-value="showFullDataComputed"
          :loading="isLoadingFullDataComputed"
          :disabled="isLoadingFullDataComputed"
          active-text="Datos en bruto"
          inactive-text="Datos filtrados"
          @change="onFullDataToggle"
          class="full-data-switch"
        />
        <el-tooltip
          content="Datos completos muestran valores raw sin filtros Savitzky-Golay aplicados. Útil para análisis detallado y debugging."
          placement="bottom"
        >
          <i class="el-icon-question info-icon"></i>
        </el-tooltip>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import CustomDatePicker from './CustomDatePicker.vue'

const props = defineProps({
  activeDay: { type: Boolean, default: false },
  activeWeek: { type: Boolean, default: false },
  activeMonth: { type: Boolean, default: false },
  isCustomPeriod: { type: Boolean, default: false },
  displayPremium: { type: String, default: 'block' },
  isStaff: { type: Boolean, default: false },
  showFullDataComputed: { type: Boolean, default: false },
  isLoadingFullDataComputed: { type: Boolean, default: false }
})

const emit = defineEmits(['period-change', 'filter-click', 'full-data-toggle', 'custom-date-change'])

const customDateRange = ref([])

// ✅ Simplemente re-emitir (sin lógica compleja)
const onPeriodClick = (period) => emit('period-change', period)
const onFilterClick = () => emit('filter-click')
const onFullDataToggle = (value) => emit('full-data-toggle', value)
const onApplyCustomDate = (dateRange) => emit('custom-date-change', dateRange)
</script>