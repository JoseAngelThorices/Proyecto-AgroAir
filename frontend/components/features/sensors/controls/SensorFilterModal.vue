<template>
  <div v-if="show" class="filter-modal-backdrop" @click.self="handleBackdropClick">
    <div class="filter-modal">
      <div class="filter-modal-header">TIPOS DE SENSORES</div>

      <div v-if="sensorTypeOptions.length === 0" class="no-sensors-message">
        <p>No hay sensores disponibles en la finca actual.</p>
        <p class="hint">Carga primero los datos de sensores seleccionando un período de tiempo.</p>
      </div>

      <div v-else class="filter-list">
        <label v-for="opt in sensorTypeOptions" :key="opt.value" class="filter-item">
          <input
            type="checkbox"
            :checked="selectedTypes[opt.value]"
            @change="handleTypeChange(opt.value)"
          />
          <span>{{ opt.label }}</span>
        </label>
      </div>

      <div class="filter-actions filter-actions-row">
        <button
          class="apply-btn"
          @click="handleApply"
          :disabled="sensorTypeOptions.length === 0">
          Aplicar
        </button>
        <button class="close-modal-btn" @click="handleClose">Cerrar</button>
      </div>
    </div>
  </div>
</template>

<script setup>
// Props
const props = defineProps({
  show: { type: Boolean, default: false },
  sensorTypeOptions: { type: Array, default: () => [] },
  selectedTypes: { type: Object, default: () => ({}) }
})

// Emits
const emit = defineEmits(['update:show', 'update:selectedTypes', 'apply-filter', 'close-filter'])

// ✅ Handlers inmutables
const handleBackdropClick = () => {
  emit('close-filter')
}

const handleTypeChange = (sensorType) => {
  // ✅ Crear nuevo objeto (inmutabilidad)
  const newSelection = {
    ...props.selectedTypes,
    [sensorType]: !props.selectedTypes[sensorType]
  }
  
  emit('update:selectedTypes', newSelection)
}

const handleApply = () => {
  emit('apply-filter')
}

const handleClose = () => {
  emit('close-filter')
}
</script>
