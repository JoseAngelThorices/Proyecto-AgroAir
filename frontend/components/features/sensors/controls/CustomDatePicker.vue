<template>
  <div v-if="isStaff" class="custom-date-picker-container">
    <el-date-picker
      v-model="localDateRange"
      :shortcuts="pickerShortcuts"
      :disabled-date="disabledDate"
      :start-placeholder="$t('Start Date')"
      :end-placeholder="$t('End Date')"
      type="datetimerange"
      class="custom-date-picker"
      @change="onDateChange"
    />
    <button 
      class="apply-date-btn"
      :disabled="!hasValidDateRange"
      @click="applyCustomDate"
    >
      Aplicar
    </button>
  </div>
</template>

<script setup>
import dayjs from 'dayjs'
import { ElDatePicker } from 'element-plus'
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'

const props = defineProps({
  isStaff: { type: Boolean, default: false },
  modelValue: { type: Array, default: () => [] }
})

const emit = defineEmits(['update:modelValue', 'apply-custom-date'])

const { t } = useI18n()

const localDateRange = ref(props.modelValue.length > 0 ? props.modelValue : [])

const hasValidDateRange = computed(() => {
  return localDateRange.value && localDateRange.value.length === 2
})

// Deshabilitar fechas futuras
const disabledDate = (date) => {
  return dayjs(date).isAfter(dayjs())
}

// Shortcuts para selección rápida
const pickerShortcuts = [
  {
    text: 'Última hora',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000)
      return [start, end]
    }
  },
  {
    text: 'Últimas 6 horas',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 6)
      return [start, end]
    }
  },
  {
    text: 'Últimas 12 horas',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 12)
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
  },
  {
    text: '3 días',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 3)
      return [start, end]
    }
  },
  {
    text: 'Semana',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setTime(start.getTime() - 3600 * 1000 * 24 * 7)
      return [start, end]
    }
  }
]

const onDateChange = (value) => {
  localDateRange.value = value
  emit('update:modelValue', value)
}

const applyCustomDate = () => {
  if (hasValidDateRange.value) {
    emit('apply-custom-date', localDateRange.value)
  }
}
</script>

<style lang="scss">
/* Sobrescribir ancho fijo de Element Plus - debe ser NO scoped */
.custom-date-picker.el-date-editor.el-input,
.custom-date-picker.el-date-editor.el-input__wrapper {
  width: 95% !important;
}

/* Ocultar shortcuts y segundo mes en móvil */
@media (max-width: 767px) {
  /* Ocultar panel de shortcuts a la izquierda */
  .el-picker-panel__sidebar {
    display: none !important;
  }

  /* Ocultar el segundo mes (mes próximo) */
  .el-date-range-picker__content:last-child {
    display: none !important;
  }

  /* Centrar todo el panel del picker */
  .el-picker-panel.el-date-range-picker {
    width: auto !important;
    max-width: 95vw !important;
    margin: 0 auto !important;
  }

  /* Centrar el body del panel */
  .el-picker-panel__body {
    width: fit-content !important;
    min-width: auto !important;
    margin: 0 auto !important;
  }
}
</style>

