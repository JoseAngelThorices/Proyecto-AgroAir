<template>
  <BaseCard
    :title="cropType.name"
    :subtitle="`Estado: ${statusLabel}`"
    :variant="cardVariant"
    :hover="hover"
    :clickable="clickable"
    @click="handleCardClick"
    class="crop-status-widget"
  >
    <template #header>
      <div class="crop-header-actions">
        <BaseButton
          variant="text"
          size="small"
          @click.stop="handleViewDetails"
          title="Ver detalles del cultivo"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
            <circle cx="12" cy="12" r="3"></circle>
          </svg>
        </BaseButton>

        <BaseButton
          variant="text"
          size="small"
          @click.stop="handleManage"
          title="Gestionar cultivo"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="3"></circle>
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1 1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
          </svg>
        </BaseButton>
      </div>
    </template>

    <div class="crop-content">
      <!-- Estado del crecimiento -->
      <div class="growth-status">
        <div class="growth-progress">
          <div class="progress-header">
            <span class="progress-label">Progreso del cultivo</span>
            <span class="progress-percentage">{{ growthPercentage }}%</span>
          </div>

          <div class="progress-bar">
            <div
              class="progress-fill"
              :class="growthStatusClass"
              :style="{ width: `${growthPercentage}%` }"
            ></div>
          </div>

          <div class="growth-stage">
            <BaseBadge :variant="growthStatusVariant" size="small">
              {{ growthStageLabel }}
            </BaseBadge>
          </div>
        </div>
      </div>

      <!-- Información del cultivo -->
      <div class="crop-info-grid">
        <div class="info-item">
          <div class="info-label">Categoría</div>
          <div class="info-value">{{ getCategoryLabel(cropType.category) }}</div>
        </div>

        <div class="info-item">
          <div class="info-label">Temporada</div>
          <div class="info-value">{{ getSeasonLabel(cropType.growing_season) }}</div>
        </div>

        <div class="info-item">
          <div class="info-label">Riego requerido</div>
          <div class="info-value">{{ cropType.water_requirements.daily_min }}-{{ cropType.water_requirements.daily_max }} mm/día</div>
        </div>

        <div class="info-item">
          <div class="info-label">Temperatura óptima</div>
          <div class="info-value">{{ cropType.optimal_conditions.temperature.min }}°C - {{ cropType.optimal_conditions.temperature.max }}°C</div>
        </div>
      </div>

      <!-- Condiciones actuales -->
      <div class="current-conditions" v-if="currentConditions">
        <h6 class="section-title">Condiciones Actuales</h6>

        <div class="conditions-grid">
          <div class="condition-item">
            <div class="condition-icon">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="5"></circle>
                <path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"></path>
              </svg>
            </div>
            <div class="condition-info">
              <span class="condition-label">Temperatura</span>
              <span class="condition-value" :class="getTemperatureStatus(currentConditions.temperature)">
                {{ currentConditions.temperature.toFixed(1) }}°C
              </span>
            </div>
          </div>

          <div class="condition-item">
            <div class="condition-icon">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2.25a.75.75 0 0 0-.75.75v2.25a.75.75 0 0 0 .75.75h.75a.75.75 0 0 0 .75-.75V3a.75.75 0 0 0-.75-.75H12z"></path>
                <path d="M12 9a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0v-6a3 3 0 0 0-3-3z"></path>
                <path d="M6 12h12"></path>
                <path d="M9 15h6"></path>
              </svg>
            </div>
            <div class="condition-info">
              <span class="condition-label">Humedad</span>
              <span class="condition-value" :class="getHumidityStatus(currentConditions.humidity)">
                {{ currentConditions.humidity.toFixed(1) }}%
              </span>
            </div>
          </div>

          <div class="condition-item">
            <div class="condition-icon">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2L2 7l10 5 10-5-10-5z"></path>
                <path d="M2 17l10 5 10-5"></path>
                <path d="M2 12l10 5 10-5"></path>
              </svg>
            </div>
            <div class="condition-info">
              <span class="condition-label">Humedad suelo</span>
              <span class="condition-value" :class="getSoilMoistureStatus(currentConditions.soil_moisture)">
                {{ currentConditions.soil_moisture.toFixed(1) }}%
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Alertas y recomendaciones -->
      <div class="alerts-section" v-if="alerts && alerts.length > 0">
        <h6 class="section-title">Alertas</h6>

        <div class="alerts-list">
          <BaseAlert
            v-for="alert in alerts.slice(0, 2)"
            :key="alert.id"
            :variant="alert.severity"
            :title="alert.title"
            :message="alert.message"
            size="small"
            dismissible
          />
        </div>

        <div v-if="alerts.length > 2" class="more-alerts">
          +{{ alerts.length - 2 }} alertas más
        </div>
      </div>

      <!-- Próximas tareas -->
      <div class="tasks-section" v-if="upcomingTasks && upcomingTasks.length > 0">
        <h6 class="section-title">Próximas Tareas</h6>

        <div class="tasks-list">
          <div
            v-for="task in upcomingTasks.slice(0, 3)"
            :key="task.id"
            class="task-item"
          >
            <div class="task-info">
              <span class="task-name">{{ task.name }}</span>
              <span class="task-due">{{ formatDueDate(task.due_date) }}</span>
            </div>
            <BaseBadge :variant="getTaskPriorityVariant(task.priority)" size="small">
              {{ getTaskPriorityLabel(task.priority) }}
            </BaseBadge>
          </div>
        </div>
      </div>
    </div>

    <template #footer>
      <div class="crop-footer">
        <div class="crop-stats">
          <div class="stat-item">
            <span class="stat-label">Días desde siembra</span>
            <span class="stat-value">{{ daysSincePlanting }}</span>
          </div>

          <div class="stat-item">
            <span class="stat-label">Días hasta cosecha</span>
            <span class="stat-value">{{ daysUntilHarvest }}</span>
          </div>
        </div>

        <div class="crop-actions">
          <BaseButton
            variant="outline-primary"
            size="small"
            @click.stop="handleViewAnalytics"
          >
            Analytics
          </BaseButton>
        </div>
      </div>
    </template>
  </BaseCard>
</template>

<script setup>
import BaseAlert from '@/components/base/BaseAlert.vue'
import BaseBadge from '@/components/base/BaseBadge.vue'
import BaseButton from '@/components/base/BaseButton.vue'
import BaseCard from '@/components/base/BaseCard.vue'
import { differenceInDays, format } from 'date-fns'
import { es } from 'date-fns/locale'
import { computed } from 'vue'

// Props
const props = defineProps({
  cropType: {
    type: Object,
    required: true,
    validator: (value) => {
      return value &&
             typeof value === 'object' &&
             value.id &&
             value.name &&
             value.category &&
             value.growing_season &&
             value.optimal_conditions
    }
  },
  plantingDate: {
    type: Date,
    default: null
  },
  expectedHarvestDate: {
    type: Date,
    default: null
  },
  currentConditions: {
    type: Object,
    default: null
  },
  alerts: {
    type: Array,
    default: () => []
  },
  upcomingTasks: {
    type: Array,
    default: () => []
  },
  status: {
    type: String,
    default: 'growing',
    validator: (value) => ['planning', 'planting', 'growing', 'flowering', 'fruiting', 'ripening', 'harvesting', 'harvested', 'failed'].includes(value)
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
const emit = defineEmits(['view-details', 'manage', 'view-analytics', 'click'])

// Computed
const statusLabel = computed(() => {
  const labels = {
    planning: 'Planificación',
    planting: 'Siembra',
    growing: 'Crecimiento',
    flowering: 'Floración',
    fruiting: 'Fructificación',
    ripening: 'Maduración',
    harvesting: 'Cosecha',
    harvested: 'Cosechado',
    failed: 'Fallido'
  }
  return labels[props.status] || 'Desconocido'
})

const cardVariant = computed(() => {
  const variants = {
    planning: 'secondary',
    planting: 'info',
    growing: 'success',
    flowering: 'primary',
    fruiting: 'warning',
    ripening: 'warning',
    harvesting: 'danger',
    harvested: 'light',
    failed: 'danger'
  }
  return variants[props.status] || 'default'
})

const growthPercentage = computed(() => {
  if (!props.plantingDate || !props.expectedHarvestDate) return 0

  const totalDays = differenceInDays(props.expectedHarvestDate, props.plantingDate)
  const elapsedDays = differenceInDays(new Date(), props.plantingDate)

  if (totalDays <= 0) return 0
  return Math.min(Math.max(Math.round((elapsedDays / totalDays) * 100), 0), 100)
})

const growthStatusClass = computed(() => {
  const percentage = growthPercentage.value
  if (percentage < 25) return 'early'
  if (percentage < 50) return 'mid-early'
  if (percentage < 75) return 'mid-late'
  return 'late'
})

const growthStatusVariant = computed(() => {
  const percentage = growthPercentage.value
  if (percentage < 25) return 'info'
  if (percentage < 50) return 'primary'
  if (percentage < 75) return 'warning'
  return 'success'
})

const growthStageLabel = computed(() => {
  const percentage = growthPercentage.value
  if (percentage < 25) return 'Temprana'
  if (percentage < 50) return 'Media temprana'
  if (percentage < 75) return 'Media tardía'
  return 'Tardía'
})

const daysSincePlanting = computed(() => {
  if (!props.plantingDate) return 0
  return differenceInDays(new Date(), props.plantingDate)
})

const daysUntilHarvest = computed(() => {
  if (!props.expectedHarvestDate) return 0
  const days = differenceInDays(props.expectedHarvestDate, new Date())
  return Math.max(days, 0)
})

// Methods
const getCategoryLabel = (category) => {
  const labels = {
    cereals: 'Cereales',
    legumes: 'Legumbres',
    vegetables: 'Verduras',
    fruits: 'Frutas',
    nuts: 'Frutos secos',
    oilseeds: 'Oleaginosas',
    fibers: 'Fibras',
    forages: 'Forrajes',
    spices: 'Especias',
    beverages: 'Bebidas'
  }
  return labels[category] || category
}

const getSeasonLabel = (season) => {
  const startMonth = new Date(2000, season.start_month - 1, 1).toLocaleDateString('es-ES', { month: 'short' })
  const endMonth = new Date(2000, season.end_month - 1, 1).toLocaleDateString('es-ES', { month: 'short' })
  return `${startMonth} - ${endMonth}`
}

const getTemperatureStatus = (temperature) => {
  const optimal = props.cropType.optimal_conditions.temperature
  if (temperature >= optimal.min && temperature <= optimal.max) return 'optimal'
  if (temperature >= optimal.min - 5 && temperature <= optimal.max + 5) return 'acceptable'
  return 'critical'
}

const getHumidityStatus = (humidity) => {
  const optimal = props.cropType.optimal_conditions.humidity
  if (humidity >= optimal.min && humidity <= optimal.max) return 'optimal'
  if (humidity >= optimal.min - 10 && humidity <= optimal.max + 10) return 'acceptable'
  return 'critical'
}

const getSoilMoistureStatus = (moisture) => {
  // Assuming optimal soil moisture is between 40-80% for most crops
  if (moisture >= 40 && moisture <= 80) return 'optimal'
  if (moisture >= 20 && moisture <= 90) return 'acceptable'
  return 'critical'
}

const getTaskPriorityVariant = (priority) => {
  const variants = {
    low: 'secondary',
    medium: 'warning',
    high: 'danger',
    critical: 'danger'
  }
  return variants[priority] || 'secondary'
}

const getTaskPriorityLabel = (priority) => {
  const labels = {
    low: 'Baja',
    medium: 'Media',
    high: 'Alta',
    critical: 'Crítica'
  }
  return labels[priority] || priority
}

const formatDueDate = (date) => {
  const dueDate = new Date(date)
  const now = new Date()
  const diffDays = differenceInDays(dueDate, now)

  if (diffDays < 0) return 'Vencida'
  if (diffDays === 0) return 'Hoy'
  if (diffDays === 1) return 'Mañana'
  if (diffDays < 7) return `En ${diffDays} días`

  return format(dueDate, 'dd/MM', { locale: es })
}

const handleCardClick = () => {
  emit('click', {
    cropType: props.cropType,
    status: props.status,
    plantingDate: props.plantingDate,
    expectedHarvestDate: props.expectedHarvestDate
  })
}

const handleViewDetails = () => {
  emit('view-details', props.cropType)
}

const handleManage = () => {
  emit('manage', props.cropType)
}

const handleViewAnalytics = () => {
  emit('view-analytics', props.cropType)
}
</script>

<style lang="scss" scoped>
.crop-status-widget {
  height: 100%;
}

.crop-header-actions {
  display: flex;
  gap: 0.25rem;
}

.crop-content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.growth-status {
  padding: 1rem;
  background-color: rgba(0, 123, 255, 0.05);
  border-radius: 0.5rem;
  border: 1px solid rgba(0, 123, 255, 0.1);
}

.growth-progress {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.progress-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #495057;
}

.progress-percentage {
  font-size: 0.875rem;
  font-weight: 700;
  color: #007bff;
}

.progress-bar {
  width: 100%;
  height: 8px;
  background-color: #e9ecef;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.3s ease;

  &.early {
    background-color: #17a2b8;
  }

  &.mid-early {
    background-color: #007bff;
  }

  &.mid-late {
    background-color: #ffc107;
  }

  &.late {
    background-color: #28a745;
  }
}

.growth-stage {
  display: flex;
  justify-content: center;
}

.crop-info-grid {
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

.section-title {
  margin: 0 0 1rem 0;
  font-size: 1rem;
  font-weight: 600;
  color: #495057;
}

.current-conditions {
  padding: 1rem;
  background-color: rgba(40, 167, 69, 0.05);
  border-radius: 0.5rem;
  border: 1px solid rgba(40, 167, 69, 0.1);
}

.conditions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 1rem;
}

.condition-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.condition-icon {
  color: #6c757d;
  flex-shrink: 0;
}

.condition-info {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.condition-label {
  font-size: 0.75rem;
  color: #6c757d;
}

.condition-value {
  font-size: 0.875rem;
  font-weight: 600;

  &.optimal {
    color: #28a745;
  }

  &.acceptable {
    color: #ffc107;
  }

  &.critical {
    color: #dc3545;
  }
}

.alerts-section {
  padding: 1rem;
  background-color: rgba(220, 53, 69, 0.05);
  border-radius: 0.5rem;
  border: 1px solid rgba(220, 53, 69, 0.1);
}

.alerts-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.more-alerts {
  margin-top: 0.5rem;
  font-size: 0.75rem;
  color: #6c757d;
  text-align: center;
  font-style: italic;
}

.tasks-section {
  padding: 1rem;
  background-color: rgba(255, 193, 7, 0.05);
  border-radius: 0.5rem;
  border: 1px solid rgba(255, 193, 7, 0.1);
}

.tasks-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.task-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem;
  background-color: #f8f9fa;
  border-radius: 0.375rem;
  border: 1px solid #dee2e6;
}

.task-info {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.task-name {
  font-size: 0.875rem;
  font-weight: 500;
  color: #495057;
}

.task-due {
  font-size: 0.75rem;
  color: #6c757d;
}

.crop-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 1rem;
  border-top: 1px solid #dee2e6;
}

.crop-stats {
  display: flex;
  gap: 1rem;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
  text-align: center;
}

.stat-label {
  font-size: 0.75rem;
  color: #6c757d;
}

.stat-value {
  font-size: 0.875rem;
  font-weight: 600;
  color: #495057;
}

.crop-actions {
  display: flex;
  gap: 0.5rem;
}

// Dark theme support
@media (prefers-color-scheme: dark) {
  .growth-status {
    background-color: rgba(0, 123, 255, 0.1);
    border-color: rgba(0, 123, 255, 0.2);
  }

  .progress-label {
    color: #e9ecef;
  }

  .progress-percentage {
    color: #4dabf7;
  }

  .progress-bar {
    background-color: #495057;
  }

  .info-label {
    color: #adb5bd;
  }

  .info-value {
    color: #e9ecef;
  }

  .section-title {
    color: #e9ecef;
  }

  .current-conditions {
    background-color: rgba(40, 167, 69, 0.1);
    border-color: rgba(40, 167, 69, 0.2);
  }

  .condition-label {
    color: #adb5bd;
  }

  .condition-value {
    &.optimal {
      color: #51cf66;
    }

    &.acceptable {
      color: #ffd43b;
    }

    &.critical {
      color: #ff6b6b;
    }
  }

  .alerts-section {
    background-color: rgba(220, 53, 69, 0.1);
    border-color: rgba(220, 53, 69, 0.2);
  }

  .more-alerts {
    color: #adb5bd;
  }

  .tasks-section {
    background-color: rgba(255, 193, 7, 0.1);
    border-color: rgba(255, 193, 7, 0.2);
  }

  .task-item {
    background-color: #343a40;
    border-color: #495057;
  }

  .task-name {
    color: #e9ecef;
  }

  .task-due {
    color: #adb5bd;
  }

  .crop-footer {
    border-top-color: #495057;
  }

  .stat-label {
    color: #adb5bd;
  }

  .stat-value {
    color: #e9ecef;
  }
}
</style>