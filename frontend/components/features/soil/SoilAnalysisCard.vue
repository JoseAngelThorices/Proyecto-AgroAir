<template>
  <BaseCard
    title="Análisis de Suelo"
    :subtitle="`Realizado el ${formatDate(analysis.analysis_date)}`"
    variant="info"
    :hover="hover"
    :clickable="clickable"
    @click="handleCardClick"
    class="soil-analysis-card"
  >
    <template #header>
      <div class="soil-header-actions">
        <BaseButton
          variant="text"
          size="small"
          @click.stop="handleViewDetails"
          title="Ver análisis completo"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
            <circle cx="12" cy="12" r="3"></circle>
          </svg>
        </BaseButton>

        <BaseButton
          variant="text"
          size="small"
          @click.stop="handleDownloadReport"
          title="Descargar reporte"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
            <polyline points="7,10 12,15 17,10"></polyline>
            <line x1="12" y1="15" x2="12" y2="3"></line>
          </svg>
        </BaseButton>
      </div>
    </template>

    <div class="soil-content">
      <!-- pH del suelo -->
      <div class="ph-section">
        <div class="ph-header">
          <div class="ph-icon">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M9 12l2 2 4-4"></path>
              <path d="M21 12c-1 0-3-1-3-3s2-3 3-3 3 1 3 3-2 3-3 3"></path>
              <path d="M3 12c1 0 3-1 3-3s-2-3-3-3-3 1-3 3 2 3 3 3"></path>
              <path d="M12 3v18"></path>
            </svg>
          </div>
          <div class="ph-info">
            <span class="ph-label">pH del suelo</span>
            <div class="ph-value-section">
              <span class="ph-value">{{ analysis.ph.toFixed(1) }}</span>
              <BaseBadge :variant="phStatusVariant" size="small">
                {{ phStatusLabel }}
              </BaseBadge>
            </div>
          </div>
        </div>

        <div class="ph-scale">
          <div class="ph-scale-bar">
            <div
              class="ph-indicator"
              :style="{ left: `${getPhPosition(analysis.ph)}%` }"
            ></div>
          </div>
          <div class="ph-scale-labels">
            <span>Ácido</span>
            <span>Neutro</span>
            <span>Alcalino</span>
          </div>
        </div>
      </div>

      <!-- Nutrientes principales -->
      <div class="nutrients-section">
        <h6 class="section-title">Nutrientes Principales</h6>

        <div class="nutrients-grid">
          <div class="nutrient-item">
            <div class="nutrient-header">
              <span class="nutrient-symbol">N</span>
              <span class="nutrient-name">Nitrógeno</span>
            </div>
            <div class="nutrient-value">
              <span class="value">{{ analysis.nutrients.nitrogen }}</span>
              <span class="unit">mg/kg</span>
            </div>
            <BaseBadge :variant="getNutrientStatus('nitrogen', analysis.nutrients.nitrogen)" size="small">
              {{ getNutrientStatusLabel('nitrogen', analysis.nutrients.nitrogen) }}
            </BaseBadge>
          </div>

          <div class="nutrient-item">
            <div class="nutrient-header">
              <span class="nutrient-symbol">P</span>
              <span class="nutrient-name">Fósforo</span>
            </div>
            <div class="nutrient-value">
              <span class="value">{{ analysis.nutrients.phosphorus }}</span>
              <span class="unit">mg/kg</span>
            </div>
            <BaseBadge :variant="getNutrientStatus('phosphorus', analysis.nutrients.phosphorus)" size="small">
              {{ getNutrientStatusLabel('phosphorus', analysis.nutrients.phosphorus) }}
            </BaseBadge>
          </div>

          <div class="nutrient-item">
            <div class="nutrient-header">
              <span class="nutrient-symbol">K</span>
              <span class="nutrient-name">Potasio</span>
            </div>
            <div class="nutrient-value">
              <span class="value">{{ analysis.nutrients.potassium }}</span>
              <span class="unit">mg/kg</span>
            </div>
            <BaseBadge :variant="getNutrientStatus('potassium', analysis.nutrients.potassium)" size="small">
              {{ getNutrientStatusLabel('potassium', analysis.nutrients.potassium) }}
            </BaseBadge>
          </div>
        </div>
      </div>

      <!-- Textura del suelo -->
      <div class="texture-section" v-if="analysis.texture_analysis">
        <h6 class="section-title">Textura del Suelo</h6>

        <div class="texture-composition">
          <div class="texture-bars">
            <div class="texture-bar">
              <div class="texture-fill sand" :style="{ width: `${analysis.texture_analysis.sand}%` }">
                <span class="texture-label">Arena</span>
                <span class="texture-percentage">{{ analysis.texture_analysis.sand }}%</span>
              </div>
            </div>

            <div class="texture-bar">
              <div class="texture-fill silt" :style="{ width: `${analysis.texture_analysis.silt}%` }">
                <span class="texture-label">Limo</span>
                <span class="texture-percentage">{{ analysis.texture_analysis.silt }}%</span>
              </div>
            </div>

            <div class="texture-bar">
              <div class="texture-fill clay" :style="{ width: `${analysis.texture_analysis.clay}%` }">
                <span class="texture-label">Arcilla</span>
                <span class="texture-percentage">{{ analysis.texture_analysis.clay }}%</span>
              </div>
            </div>
          </div>

          <div class="texture-type">
            <BaseBadge variant="info" size="small">
              {{ getSoilTextureType() }}
            </BaseBadge>
          </div>
        </div>
      </div>

      <!-- Materia orgánica -->
      <div class="organic-matter-section">
        <div class="organic-matter-info">
          <div class="organic-matter-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"></path>
            </svg>
          </div>
          <div class="organic-matter-details">
            <span class="organic-matter-label">Materia Orgánica</span>
            <div class="organic-matter-value">
              <span class="value">{{ analysis.organic_matter.toFixed(1) }}</span>
              <span class="unit">%</span>
            </div>
          </div>
        </div>

        <BaseBadge :variant="organicMatterStatusVariant" size="small">
          {{ organicMatterStatusLabel }}
        </BaseBadge>
      </div>

      <!-- Conductividad eléctrica -->
      <div class="conductivity-section">
        <div class="conductivity-info">
          <div class="conductivity-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"></path>
            </svg>
          </div>
          <div class="conductivity-details">
            <span class="conductivity-label">Conductividad Eléctrica</span>
            <div class="conductivity-value">
              <span class="value">{{ analysis.electrical_conductivity.toFixed(2) }}</span>
              <span class="unit">dS/m</span>
            </div>
          </div>
        </div>

        <BaseBadge :variant="conductivityStatusVariant" size="small">
          {{ conductivityStatusLabel }}
        </BaseBadge>
      </div>

      <!-- Recomendaciones -->
      <div class="recommendations-section" v-if="analysis.recommendations">
        <h6 class="section-title">Recomendaciones</h6>

        <div class="recommendations-list">
          <div v-if="analysis.recommendations.fertilization" class="recommendation-item">
            <BaseBadge variant="success" size="small">Fertilización</BaseBadge>
            <span class="recommendation-text">
              N: {{ analysis.recommendations.fertilization.nitrogen }} kg/ha,
              P: {{ analysis.recommendations.fertilization.phosphorus }} kg/ha,
              K: {{ analysis.recommendations.fertilization.potassium }} kg/ha
            </span>
          </div>

          <div v-if="analysis.recommendations.ph_adjustment" class="recommendation-item">
            <BaseBadge variant="warning" size="small">Ajuste de pH</BaseBadge>
            <span class="recommendation-text">
              {{ analysis.recommendations.ph_adjustment.amendment_type }}:
              {{ analysis.recommendations.ph_adjustment.amount }} kg/ha
            </span>
          </div>

          <div v-if="analysis.recommendations.amendments" class="recommendation-item">
            <BaseBadge variant="info" size="small">Enmiendas</BaseBadge>
            <span class="recommendation-text">
              {{ analysis.recommendations.amendments.organic_matter.type }}:
              {{ analysis.recommendations.amendments.organic_matter.amount }} ton/ha
            </span>
          </div>
        </div>
      </div>
    </div>

    <template #footer>
      <div class="soil-footer">
        <div class="soil-actions">
          <BaseButton
            variant="outline-primary"
            size="small"
            @click.stop="handleViewTrends"
          >
            Ver Tendencias
          </BaseButton>

          <BaseButton
            variant="outline-secondary"
            size="small"
            @click.stop="handleScheduleNext"
          >
            Programar Siguiente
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

// Props
const props = defineProps({
  analysis: {
    type: Object,
    required: true,
    validator: (value) => {
      return value &&
             typeof value === 'object' &&
             value.analysis_date &&
             typeof value.ph === 'number' &&
             value.nutrients &&
             typeof value.organic_matter === 'number'
    }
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
const emit = defineEmits(['view-details', 'download-report', 'view-trends', 'schedule-next', 'click'])

// Computed
const phStatusVariant = computed(() => {
  const ph = props.analysis.ph
  if (ph >= 6.0 && ph <= 7.5) return 'success'
  if (ph >= 5.5 && ph <= 8.0) return 'warning'
  return 'danger'
})

const phStatusLabel = computed(() => {
  const ph = props.analysis.ph
  if (ph >= 6.0 && ph <= 7.5) return 'Óptimo'
  if (ph >= 5.5 && ph <= 8.0) return 'Aceptable'
  if (ph < 5.5) return 'Muy ácido'
  return 'Muy alcalino'
})

const organicMatterStatusVariant = computed(() => {
  const om = props.analysis.organic_matter
  if (om >= 3.0) return 'success'
  if (om >= 1.5) return 'warning'
  return 'danger'
})

const organicMatterStatusLabel = computed(() => {
  const om = props.analysis.organic_matter
  if (om >= 3.0) return 'Excelente'
  if (om >= 1.5) return 'Buena'
  return 'Baja'
})

const conductivityStatusVariant = computed(() => {
  const ec = props.analysis.electrical_conductivity
  if (ec <= 2.0) return 'success'
  if (ec <= 4.0) return 'warning'
  return 'danger'
})

const conductivityStatusLabel = computed(() => {
  const ec = props.analysis.electrical_conductivity
  if (ec <= 2.0) return 'Normal'
  if (ec <= 4.0) return 'Salino'
  return 'Muy salino'
})

// Methods
const formatDate = (date) => {
  return format(new Date(date), 'dd/MM/yyyy', { locale: es })
}

const getPhPosition = (ph) => {
  // Convert pH value to percentage position on scale (0-14 range)
  return Math.min(Math.max((ph / 14) * 100, 0), 100)
}

const getNutrientStatus = (nutrient, value) => {
  const ranges = {
    nitrogen: { low: 0, medium: 10, high: 25 },
    phosphorus: { low: 0, medium: 15, high: 30 },
    potassium: { low: 0, medium: 100, high: 200 }
  }

  const range = ranges[nutrient]
  if (value >= range.high) return 'success'
  if (value >= range.medium) return 'warning'
  return 'danger'
}

const getNutrientStatusLabel = (nutrient, value) => {
  const ranges = {
    nitrogen: { low: 0, medium: 10, high: 25 },
    phosphorus: { low: 0, medium: 15, high: 30 },
    potassium: { low: 0, medium: 100, high: 200 }
  }

  const range = ranges[nutrient]
  if (value >= range.high) return 'Alto'
  if (value >= range.medium) return 'Medio'
  return 'Bajo'
}

const getSoilTextureType = () => {
  if (!props.analysis.texture_analysis) return 'Desconocido'

  const { sand, silt, clay } = props.analysis.texture_analysis

  if (sand >= 85) return 'Arena'
  if (silt >= 80) return 'Limo'
  if (clay >= 40) return 'Arcilla'

  if (sand >= 43 && clay >= 27) return 'Arcilla arenosa'
  if (sand >= 43 && silt >= 28) return 'Limo arenoso'
  if (clay >= 27 && silt >= 28) return 'Limo arcilloso'

  if (sand >= 25 && clay >= 20) return 'Franco arcillo arenoso'
  if (sand >= 20 && silt >= 28) return 'Franco limoso'
  if (clay >= 20 && silt >= 28) return 'Franco arcillo limoso'

  return 'Franco'
}

const handleCardClick = () => {
  emit('click', props.analysis)
}

const handleViewDetails = () => {
  emit('view-details', props.analysis)
}

const handleDownloadReport = () => {
  emit('download-report', props.analysis)
}

const handleViewTrends = () => {
  emit('view-trends', props.analysis)
}

const handleScheduleNext = () => {
  emit('schedule-next', props.analysis)
}
</script>

<style lang="scss" scoped>
.soil-analysis-card {
  height: 100%;
}

.soil-header-actions {
  display: flex;
  gap: 0.25rem;
}

.soil-content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.ph-section {
  padding: 1rem;
  background-color: rgba(23, 162, 184, 0.05);
  border-radius: 0.5rem;
  border: 1px solid rgba(23, 162, 184, 0.1);
}

.ph-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.ph-icon {
  color: #17a2b8;
  flex-shrink: 0;
}

.ph-info {
  flex: 1;
}

.ph-label {
  display: block;
  font-size: 0.875rem;
  font-weight: 600;
  color: #495057;
  margin-bottom: 0.25rem;
}

.ph-value-section {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.ph-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #17a2b8;
}

.ph-scale {
  position: relative;
}

.ph-scale-bar {
  width: 100%;
  height: 8px;
  background: linear-gradient(to right,
    #dc3545 0%, #dc3545 20%,
    #ffc107 20%, #ffc107 40%,
    #28a745 40%, #28a745 60%,
    #ffc107 60%, #ffc107 80%,
    #dc3545 80%, #dc3545 100%);
  border-radius: 4px;
  position: relative;
}

.ph-indicator {
  position: absolute;
  top: -4px;
  width: 4px;
  height: 16px;
  background-color: #495057;
  border-radius: 2px;
  transform: translateX(-50%);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.ph-scale-labels {
  display: flex;
  justify-content: space-between;
  margin-top: 0.5rem;
  font-size: 0.75rem;
  color: #6c757d;
}

.section-title {
  margin: 0 0 1rem 0;
  font-size: 1rem;
  font-weight: 600;
  color: #495057;
}

.nutrients-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 1rem;
}

.nutrient-item {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  padding: 0.75rem;
  background-color: #f8f9fa;
  border-radius: 0.375rem;
  border: 1px solid #dee2e6;
}

.nutrient-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.nutrient-symbol {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  background-color: #007bff;
  color: white;
  border-radius: 50%;
  font-size: 0.75rem;
  font-weight: 700;
}

.nutrient-name {
  font-size: 0.875rem;
  font-weight: 600;
  color: #495057;
}

.nutrient-value {
  display: flex;
  align-items: baseline;
  gap: 0.25rem;
}

.value {
  font-size: 1.25rem;
  font-weight: 700;
  color: #007bff;
}

.unit {
  font-size: 0.75rem;
  color: #6c757d;
}

.texture-section {
  padding: 1rem;
  background-color: rgba(255, 193, 7, 0.05);
  border-radius: 0.5rem;
  border: 1px solid rgba(255, 193, 7, 0.1);
}

.texture-composition {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.texture-bars {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.texture-bar {
  width: 100%;
  height: 24px;
  background-color: #e9ecef;
  border-radius: 12px;
  overflow: hidden;
  position: relative;
}

.texture-fill {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 0.5rem;
  color: white;
  font-size: 0.75rem;
  font-weight: 600;
  transition: width 0.3s ease;

  &.sand {
    background-color: #fd7e14;
  }

  &.silt {
    background-color: #20c997;
  }

  &.clay {
    background-color: #6f42c1;
  }
}

.texture-label {
  flex: 1;
}

.texture-percentage {
  font-weight: 700;
}

.texture-type {
  display: flex;
  justify-content: center;
}

.organic-matter-section,
.conductivity-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem;
  background-color: #f8f9fa;
  border-radius: 0.375rem;
  border: 1px solid #dee2e6;
}

.organic-matter-info,
.conductivity-info {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.organic-matter-icon,
.conductivity-icon {
  color: #28a745;
  flex-shrink: 0;
}

.conductivity-icon {
  color: #ffc107;
}

.organic-matter-details,
.conductivity-details {
  flex: 1;
}

.organic-matter-label,
.conductivity-label {
  display: block;
  font-size: 0.875rem;
  font-weight: 600;
  color: #495057;
  margin-bottom: 0.25rem;
}

.organic-matter-value,
.conductivity-value {
  display: flex;
  align-items: baseline;
  gap: 0.25rem;
}

.recommendations-section {
  padding: 1rem;
  background-color: rgba(40, 167, 69, 0.05);
  border-radius: 0.5rem;
  border: 1px solid rgba(40, 167, 69, 0.1);
}

.recommendations-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.recommendation-item {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
}

.recommendation-text {
  font-size: 0.875rem;
  color: #495057;
  line-height: 1.4;
}

.soil-footer {
  display: flex;
  justify-content: center;
  padding-top: 1rem;
  border-top: 1px solid #dee2e6;
}

.soil-actions {
  display: flex;
  gap: 0.5rem;
}

// Dark theme support
@media (prefers-color-scheme: dark) {
  .ph-section {
    background-color: rgba(23, 162, 184, 0.1);
    border-color: rgba(23, 162, 184, 0.2);
  }

  .ph-label {
    color: #e9ecef;
  }

  .ph-value {
    color: #4dd0e1;
  }

  .ph-scale-labels {
    color: #adb5bd;
  }

  .section-title {
    color: #e9ecef;
  }

  .nutrient-item {
    background-color: #343a40;
    border-color: #495057;
  }

  .nutrient-name {
    color: #e9ecef;
  }

  .value {
    color: #4dabf7;
  }

  .unit {
    color: #adb5bd;
  }

  .texture-section {
    background-color: rgba(255, 193, 7, 0.1);
    border-color: rgba(255, 193, 7, 0.2);
  }

  .texture-bar {
    background-color: #495057;
  }

  .organic-matter-section,
  .conductivity-section {
    background-color: #343a40;
    border-color: #495057;
  }

  .organic-matter-label,
  .conductivity-label {
    color: #e9ecef;
  }

  .recommendations-section {
    background-color: rgba(40, 167, 69, 0.1);
    border-color: rgba(40, 167, 69, 0.2);
  }

  .recommendation-text {
    color: #e9ecef;
  }

  .soil-footer {
    border-top-color: #495057;
  }
}
</style>