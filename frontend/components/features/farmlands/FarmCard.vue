<template>
  <BaseCard
    :variant="cardVariant"
    :hover="hover"
    :clickable="clickable"
    @click="handleCardClick"
    class="farm-card"
  >
    <template #header>
      <div class="farm-header">
        <div class="farm-title-section">
          <h5 class="farm-name">{{ farmland.name }}</h5>
          <BaseBadge :variant="statusVariant" size="small">
            {{ statusLabel }}
          </BaseBadge>
        </div>

        <div class="farm-actions">
          <BaseButton
            variant="text"
            size="small"
            @click.stop="handleEdit"
            title="Editar finca"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
              <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
            </svg>
          </BaseButton>

          <BaseButton
            variant="text"
            size="small"
            @click.stop="handleViewDetails"
            title="Ver detalles"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
              <circle cx="12" cy="12" r="3"></circle>
            </svg>
          </BaseButton>
        </div>
      </div>
    </template>

    <div class="farm-content">
      <!-- Información básica -->
      <div class="farm-info-grid">
        <div class="info-item">
          <div class="info-label">Área</div>
          <div class="info-value">{{ formatArea(farmland.area) }}</div>
        </div>

        <div class="info-item">
          <div class="info-label">Ubicación</div>
          <div class="info-value">{{ locationString }}</div>
        </div>

        <div class="info-item" v-if="farmland.crop_type">
          <div class="info-label">Cultivo</div>
          <div class="info-value">{{ farmland.crop_type.name }}</div>
        </div>

        <div class="info-item">
          <div class="info-label">Tipo de suelo</div>
          <div class="info-value">{{ farmland.soil_type.name }}</div>
        </div>
      </div>

      <!-- Estado de sensores -->
      <div class="sensors-section" v-if="farmland.sensors && farmland.sensors.length > 0">
        <div class="sensors-header">
          <span class="sensors-title">Sensores</span>
          <BaseBadge :variant="sensorsStatusVariant" size="small">
            {{ sensorsActiveCount }}/{{ farmland.sensors.length }} activos
          </BaseBadge>
        </div>

        <div class="sensors-grid">
          <div
            v-for="sensor in farmland.sensors.slice(0, 4)"
            :key="sensor.id"
            class="sensor-item"
            :class="sensor.status"
          >
            <div class="sensor-icon">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="3"></circle>
                <path d="M12 1v6m0 6v6m11-7h-6m-6 0H1"></path>
              </svg>
            </div>
            <span class="sensor-type">{{ sensor.type }}</span>
          </div>
        </div>

        <div v-if="farmland.sensors.length > 4" class="sensors-more">
          +{{ farmland.sensors.length - 4 }} más
        </div>
      </div>

      <!-- Sistema de riego -->
      <div class="irrigation-section" v-if="farmland.irrigation_system">
        <div class="irrigation-info">
          <div class="irrigation-type">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2.25a.75.75 0 0 0-.75.75v2.25a.75.75 0 0 0 .75.75h.75a.75.75 0 0 0 .75-.75V3a.75.75 0 0 0-.75-.75H12z"></path>
              <path d="M12 9a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0v-6a3 3 0 0 0-3-3z"></path>
              <path d="M6 12h12"></path>
            </svg>
            <span>{{ farmland.irrigation_system.type }}</span>
          </div>
          <BaseBadge :variant="irrigationStatusVariant" size="small">
            {{ irrigationStatusLabel }}
          </BaseBadge>
        </div>
      </div>

      <!-- Análisis de suelo reciente -->
      <div class="soil-analysis-section" v-if="farmland.soil_analysis">
        <div class="soil-ph">
          <span class="soil-label">pH del suelo:</span>
          <BaseBadge :variant="phVariant" size="small">
            {{ farmland.soil_analysis.ph.toFixed(1) }}
          </BaseBadge>
        </div>

        <div class="soil-nutrients" v-if="showNutrients">
          <div class="nutrient-item">
            <span class="nutrient-label">N:</span>
            <span class="nutrient-value">{{ farmland.soil_analysis.nutrients.nitrogen }} mg/kg</span>
          </div>
          <div class="nutrient-item">
            <span class="nutrient-label">P:</span>
            <span class="nutrient-value">{{ farmland.soil_analysis.nutrients.phosphorus }} mg/kg</span>
          </div>
          <div class="nutrient-item">
            <span class="nutrient-label">K:</span>
            <span class="nutrient-value">{{ farmland.soil_analysis.nutrients.potassium }} mg/kg</span>
          </div>
        </div>
      </div>
    </div>

    <template #footer v-if="showFooter">
      <div class="farm-footer">
        <div class="farm-dates">
          <small class="date-created">
            Creado: {{ formatDate(farmland.created_at) }}
          </small>
          <small class="date-updated" v-if="farmland.updated_at">
            Actualizado: {{ formatDate(farmland.updated_at) }}
          </small>
        </div>

        <div class="farm-actions-footer">
          <BaseButton
            variant="outline-primary"
            size="small"
            @click.stop="handleViewAnalytics"
          >
            Ver Analytics
          </BaseButton>
        </div>
      </div>
    </template>
  </BaseCard>
</template>

<script setup>
import BaseBadge from '@/components/base/BaseBadge.vue'
import BaseButton from '@/components/base/BaseButton.vue'
import BaseCard from '@/components/base/BaseCard.vue'
import { format } from 'date-fns'
import { es } from 'date-fns/locale'
import { computed } from 'vue'

// Constants for farmland status
const FarmlandStatus = {
  ACTIVE: 'active',
  PLANTING: 'planting',
  GROWING: 'growing',
  HARVESTING: 'harvesting',
  FALLOW: 'fallow',
  MAINTENANCE: 'maintenance',
  INACTIVE: 'inactive'
}

const SensorStatus = {
  ACTIVE: 'active',
  INACTIVE: 'inactive',
  MAINTENANCE: 'maintenance',
  ERROR: 'error',
  OFFLINE: 'offline'
}

const IrrigationStatus = {
  ACTIVE: 'active',
  INACTIVE: 'inactive',
  MAINTENANCE: 'maintenance',
  ERROR: 'error'
}

// Props
const props = defineProps({
  farmland: {
    type: Object,
    required: true,
    validator: (value) => {
      return value &&
             typeof value === 'object' &&
             value.id &&
             value.name &&
             value.area &&
             value.location &&
             value.soil_type &&
             value.status &&
             Array.isArray(value.sensors)
    }
  },
  showFooter: {
    type: Boolean,
    default: true
  },
  showNutrients: {
    type: Boolean,
    default: false
  },
  hover: {
    type: Boolean,
    default: true
  },
  clickable: {
    type: Boolean,
    default: true
  }
})

// Emits
const emit = defineEmits(['edit', 'view-details', 'view-analytics', 'click'])

// Computed
const locationString = computed(() => {
  const location = props.farmland.location
  const parts = [location.city, location.region, location.country].filter(Boolean)
  return parts.join(', ') || 'Ubicación no especificada'
})

const statusVariant = computed(() => {
  switch (props.farmland.status) {
    case FarmlandStatus.ACTIVE:
      return 'success'
    case FarmlandStatus.PLANTING:
      return 'info'
    case FarmlandStatus.GROWING:
      return 'primary'
    case FarmlandStatus.HARVESTING:
      return 'warning'
    case FarmlandStatus.FALLOW:
      return 'secondary'
    case FarmlandStatus.MAINTENANCE:
      return 'danger'
    case FarmlandStatus.INACTIVE:
      return 'light'
    default:
      return 'secondary'
  }
})

const statusLabel = computed(() => {
  switch (props.farmland.status) {
    case FarmlandStatus.ACTIVE:
      return 'Activa'
    case FarmlandStatus.PLANTING:
      return 'Plantando'
    case FarmlandStatus.GROWING:
      return 'Creciendo'
    case FarmlandStatus.HARVESTING:
      return 'Cosechando'
    case FarmlandStatus.FALLOW:
      return 'En descanso'
    case FarmlandStatus.MAINTENANCE:
      return 'Mantenimiento'
    case FarmlandStatus.INACTIVE:
      return 'Inactiva'
    default:
      return 'Desconocido'
  }
})

const cardVariant = computed(() => {
  switch (props.farmland.status) {
    case FarmlandStatus.ACTIVE:
      return 'default'
    case FarmlandStatus.PLANTING:
      return 'info'
    case FarmlandStatus.GROWING:
      return 'success'
    case FarmlandStatus.HARVESTING:
      return 'warning'
    case FarmlandStatus.MAINTENANCE:
    case FarmlandStatus.INACTIVE:
      return 'light'
    default:
      return 'default'
  }
})

const sensorsActiveCount = computed(() => {
  return props.farmland.sensors?.filter(sensor => sensor.status === SensorStatus.ACTIVE).length || 0
})

const sensorsStatusVariant = computed(() => {
  const activeCount = sensorsActiveCount.value
  const totalCount = props.farmland.sensors?.length || 0

  if (activeCount === totalCount && totalCount > 0) return 'success'
  if (activeCount > 0) return 'warning'
  return 'danger'
})

const irrigationStatusVariant = computed(() => {
  if (!props.farmland.irrigation_system) return 'secondary'

  switch (props.farmland.irrigation_system.status) {
    case IrrigationStatus.ACTIVE:
      return 'success'
    case IrrigationStatus.INACTIVE:
      return 'secondary'
    case IrrigationStatus.MAINTENANCE:
      return 'warning'
    case IrrigationStatus.ERROR:
      return 'danger'
    default:
      return 'secondary'
  }
})

const irrigationStatusLabel = computed(() => {
  if (!props.farmland.irrigation_system) return 'Sin sistema'

  switch (props.farmland.irrigation_system.status) {
    case IrrigationStatus.ACTIVE:
      return 'Activo'
    case IrrigationStatus.INACTIVE:
      return 'Inactivo'
    case IrrigationStatus.MAINTENANCE:
      return 'Mantenimiento'
    case IrrigationStatus.ERROR:
      return 'Error'
    default:
      return 'Desconocido'
  }
})

const phVariant = computed(() => {
  if (!props.farmland.soil_analysis) return 'secondary'

  const ph = props.farmland.soil_analysis.ph
  if (ph >= 6.0 && ph <= 7.5) return 'success'
  if (ph >= 5.5 && ph <= 8.0) return 'warning'
  return 'danger'
})

// Methods
const formatArea = (area) => {
  return `${area.toFixed(2)} ha`
}

const formatDate = (date) => {
  return format(new Date(date), 'dd/MM/yyyy', { locale: es })
}

const handleCardClick = () => {
  emit('click', props.farmland)
}

const handleEdit = () => {
  emit('edit', props.farmland)
}

const handleViewDetails = () => {
  emit('view-details', props.farmland)
}

const handleViewAnalytics = () => {
  emit('view-analytics', props.farmland)
}
</script>

<style lang="scss" scoped>
.farm-card {
  height: 100%;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.farm-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

.farm-title-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.farm-name {
  margin: 0;
  font-size: 1.1rem;
  font-weight: 600;
  color: inherit;
  line-height: 1.3;
}

.farm-actions {
  display: flex;
  gap: 0.25rem;
  opacity: 0;
  transition: opacity 0.2s ease;
}

.farm-card:hover .farm-actions {
  opacity: 1;
}

.farm-content {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.farm-info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.info-label {
  font-size: 0.75rem;
  font-weight: 500;
  color: #6c757d;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.info-value {
  font-size: 0.875rem;
  font-weight: 500;
  color: #495057;
}

.sensors-section {
  padding: 0.75rem;
  background-color: rgba(0, 123, 255, 0.05);
  border-radius: 0.375rem;
  border: 1px solid rgba(0, 123, 255, 0.1);
}

.sensors-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.sensors-title {
  font-size: 0.875rem;
  font-weight: 600;
  color: #495057;
}

.sensors-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(80px, 1fr));
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.sensor-item {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  padding: 0.25rem 0.5rem;
  background-color: #fff;
  border-radius: 0.25rem;
  border: 1px solid #dee2e6;
  font-size: 0.75rem;

  &.active {
    border-color: #28a745;
    background-color: rgba(40, 167, 69, 0.05);
  }

  &.inactive {
    border-color: #6c757d;
    background-color: rgba(108, 117, 125, 0.05);
  }

  &.error {
    border-color: #dc3545;
    background-color: rgba(220, 53, 69, 0.05);
  }

  &.maintenance {
    border-color: #ffc107;
    background-color: rgba(255, 193, 7, 0.05);
  }

  &.offline {
    border-color: #6c757d;
    background-color: rgba(108, 117, 125, 0.05);
    opacity: 0.6;
  }
}

.sensor-icon {
  color: #6c757d;
}

.sensor-type {
  font-weight: 500;
  color: #495057;
}

.sensors-more {
  font-size: 0.75rem;
  color: #6c757d;
  text-align: center;
  font-style: italic;
}

.irrigation-section {
  padding: 0.5rem 0;
  border-top: 1px solid #dee2e6;
}

.irrigation-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.irrigation-type {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.875rem;
  font-weight: 500;
  color: #495057;

  svg {
    color: #17a2b8;
  }
}

.soil-analysis-section {
  padding: 0.5rem 0;
  border-top: 1px solid #dee2e6;
}

.soil-ph {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.soil-label {
  font-size: 0.875rem;
  font-weight: 500;
  color: #495057;
}

.soil-nutrients {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.nutrient-item {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.75rem;
}

.nutrient-label {
  font-weight: 600;
  color: #6c757d;
}

.nutrient-value {
  color: #495057;
}

.farm-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 0.75rem;
  border-top: 1px solid #dee2e6;
}

.farm-dates {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.date-created,
.date-updated {
  color: #6c757d;
  font-size: 0.75rem;
}

.farm-actions-footer {
  display: flex;
  gap: 0.5rem;
}

// Dark theme support
@media (prefers-color-scheme: dark) {
  .info-label {
    color: #adb5bd;
  }

  .info-value {
    color: #e9ecef;
  }

  .sensors-section {
    background-color: rgba(0, 123, 255, 0.1);
    border-color: rgba(0, 123, 255, 0.2);
  }

  .sensors-title {
    color: #e9ecef;
  }

  .sensor-item {
    background-color: #343a40;
    border-color: #495057;
  }

  .sensor-type {
    color: #e9ecef;
  }

  .sensors-more {
    color: #adb5bd;
  }

  .irrigation-section {
    border-top-color: #495057;
  }

  .irrigation-type {
    color: #e9ecef;
  }

  .soil-analysis-section {
    border-top-color: #495057;
  }

  .soil-label {
    color: #e9ecef;
  }

  .nutrient-label {
    color: #adb5bd;
  }

  .nutrient-value {
    color: #e9ecef;
  }

  .farm-footer {
    border-top-color: #495057;
  }

  .date-created,
  .date-updated {
    color: #adb5bd;
  }
}
</style>