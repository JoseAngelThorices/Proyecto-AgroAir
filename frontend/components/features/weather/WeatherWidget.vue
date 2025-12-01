<template>
  <BaseCard
    title="Clima Actual"
    subtitle="Condiciones meteorológicas"
    :hover="hover"
    :clickable="clickable"
    @click="handleCardClick"
    class="weather-widget"
  >
    <template #header>
      <div class="weather-header-actions">
        <BaseButton
          variant="text"
          size="small"
          @click.stop="handleViewForecast"
          title="Ver pronóstico extendido"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"></path>
            <path d="M21 3v5h-5"></path>
            <path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"></path>
            <path d="M8 16H3v5"></path>
          </svg>
        </BaseButton>

        <BaseButton
          variant="text"
          size="small"
          @click.stop="handleRefresh"
          :disabled="loading"
          title="Actualizar datos"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" :class="{ 'rotating': loading }">
            <path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"></path>
            <path d="M21 3v5h-5"></path>
            <path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"></path>
            <path d="M8 16H3v5"></path>
          </svg>
        </BaseButton>
      </div>
    </template>

    <div class="weather-content">
      <!-- Condiciones principales -->
      <div class="main-weather">
        <div class="weather-icon">
          <component :is="getWeatherIcon(currentWeather.condition)" />
        </div>

        <div class="weather-main-info">
          <div class="temperature">
            <span class="temp-value">{{ Math.round(currentWeather.temperature) }}</span>
            <span class="temp-unit">°C</span>
          </div>

          <div class="weather-condition">
            {{ getWeatherConditionLabel(currentWeather.condition) }}
          </div>

          <div class="feels-like">
            Sensación térmica: {{ Math.round(currentWeather.feels_like) }}°C
          </div>
        </div>
      </div>

      <!-- Métricas detalladas -->
      <div class="weather-metrics">
        <div class="metric-grid">
          <div class="metric-item">
            <div class="metric-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M9 12l2 2 4-4"></path>
                <path d="M21 12c.552 0 1-.448 1-1V5c0-.552-.448-1-1-1H3c-.552 0-1 .448-1 1v6c0 .552.448 1 1 1h18z"></path>
                <path d="M3 21h18"></path>
              </svg>
            </div>
            <div class="metric-info">
              <span class="metric-label">Humedad</span>
              <span class="metric-value">{{ currentWeather.humidity }}%</span>
            </div>
          </div>

          <div class="metric-item">
            <div class="metric-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M17.7 7.7a1 1 0 0 0 0-1.4l-1.4-1.4a1 1 0 0 0-1.4 0L12 8.6l-2.9-2.9a1 1 0 0 0-1.4 0L6.3 7.7a1 1 0 0 0 0 1.4l2.9 2.9L6.3 13.5a1 1 0 0 0 0 1.4l1.4 1.4a1 1 0 0 0 1.4 0L12 15.4l2.9 2.9a1 1 0 0 0 1.4 0l1.4-1.4a1 1 0 0 0 0-1.4L15.4 12l2.3-2.3z"></path>
              </svg>
            </div>
            <div class="metric-info">
              <span class="metric-label">Viento</span>
              <span class="metric-value">{{ currentWeather.wind_speed }} km/h</span>
            </div>
          </div>

          <div class="metric-item">
            <div class="metric-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2L2 7l10 5 10-5-10-5z"></path>
                <path d="M2 17l10 5 10-5"></path>
                <path d="M2 12l10 5 10-5"></path>
              </svg>
            </div>
            <div class="metric-info">
              <span class="metric-label">Presión</span>
              <span class="metric-value">{{ currentWeather.pressure }} hPa</span>
            </div>
          </div>

          <div class="metric-item">
            <div class="metric-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="5"></circle>
                <path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"></path>
              </svg>
            </div>
            <div class="metric-info">
              <span class="metric-label">UV</span>
              <span class="metric-value">{{ currentWeather.uv_index }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Pronóstico por horas -->
      <div class="hourly-forecast" v-if="hourlyForecast && hourlyForecast.length > 0">
        <h6 class="section-title">Pronóstico por horas</h6>

        <div class="hourly-grid">
          <div
            v-for="hour in hourlyForecast.slice(0, 6)"
            :key="hour.time"
            class="hour-item"
          >
            <div class="hour-time">{{ formatHour(hour.time) }}</div>
            <div class="hour-icon">
              <component :is="getWeatherIcon(hour.condition)" />
            </div>
            <div class="hour-temp">{{ Math.round(hour.temperature) }}°</div>
            <div class="hour-rain" v-if="hour.precipitation > 0">
              {{ hour.precipitation }}mm
            </div>
          </div>
        </div>
      </div>

      <!-- Alertas meteorológicas -->
      <div class="weather-alerts" v-if="alerts && alerts.length > 0">
        <h6 class="section-title">Alertas Meteorológicas</h6>

        <div class="alerts-list">
          <BaseAlert
            v-for="alert in alerts"
            :key="alert.id"
            :variant="alert.severity"
            :title="alert.title"
            :message="alert.description"
            size="small"
            dismissible
          />
        </div>
      </div>

      <!-- Información agrícola -->
      <div class="agricultural-info" v-if="agriculturalImpact">
        <h6 class="section-title">Impacto Agrícola</h6>

        <div class="impact-grid">
          <div class="impact-item">
            <BaseBadge :variant="getIrrigationImpactVariant()" size="small">
              Riego: {{ getIrrigationImpactLabel() }}
            </BaseBadge>
          </div>

          <div class="impact-item">
            <BaseBadge :variant="getFrostRiskVariant()" size="small">
              Riesgo Heladas: {{ getFrostRiskLabel() }}
            </BaseBadge>
          </div>

          <div class="impact-item">
            <BaseBadge :variant="getDroughtRiskVariant()" size="small">
              Riesgo Sequía: {{ getDroughtRiskLabel() }}
            </BaseBadge>
          </div>
        </div>

        <div class="recommendations" v-if="recommendations && recommendations.length > 0">
          <h6 class="subsection-title">Recomendaciones</h6>
          <ul class="recommendations-list">
            <li v-for="rec in recommendations" :key="rec.id" class="recommendation-item">
              {{ rec.text }}
            </li>
          </ul>
        </div>
      </div>
    </div>

    <template #footer>
      <div class="weather-footer">
        <div class="last-update">
          Actualizado: {{ formatLastUpdate(lastUpdate) }}
        </div>

        <div class="weather-actions">
          <BaseButton
            variant="outline-primary"
            size="small"
            @click.stop="handleViewDetails"
          >
            Detalles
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
import { format, formatDistanceToNow } from 'date-fns'
import { es } from 'date-fns/locale'
import { ref } from 'vue'
import {
    CloudyIcon,
    FogIcon,
    HeavyRainIcon,
    LightRainIcon,
    ModerateRainIcon,
    OvercastIcon,
    PartlyCloudyIcon,
    SnowIcon,
    SunnyIcon,
    ThunderstormIcon
} from './index.js'

// Props
const props = defineProps({
  currentWeather: {
    type: Object,
    required: true,
    validator: (value) => {
      return value &&
             typeof value === 'object' &&
             typeof value.temperature === 'number' &&
             typeof value.condition === 'string'
    }
  },
  hourlyForecast: {
    type: Array,
    default: () => []
  },
  alerts: {
    type: Array,
    default: () => []
  },
  agriculturalImpact: {
    type: Boolean,
    default: true
  },
  recommendations: {
    type: Array,
    default: () => []
  },
  lastUpdate: {
    type: Date,
    default: () => new Date()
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
const emit = defineEmits(['view-forecast', 'refresh', 'view-details', 'click'])

// Reactive data
const loading = ref(false)

// Computed
const weatherIcons = {
  sunny: SunnyIcon,
  partly_cloudy: PartlyCloudyIcon,
  cloudy: CloudyIcon,
  overcast: OvercastIcon,
  light_rain: LightRainIcon,
  moderate_rain: ModerateRainIcon,
  heavy_rain: HeavyRainIcon,
  thunderstorm: ThunderstormIcon,
  snow: SnowIcon,
  fog: FogIcon
}

// Methods
const getWeatherIcon = (condition) => {
  return weatherIcons[condition] || SunnyIcon
}

const getWeatherConditionLabel = (condition) => {
  const labels = {
    sunny: 'Soleado',
    partly_cloudy: 'Parcialmente nublado',
    cloudy: 'Nublado',
    overcast: 'Cubierto',
    light_rain: 'Lluvia ligera',
    moderate_rain: 'Lluvia moderada',
    heavy_rain: 'Lluvia intensa',
    thunderstorm: 'Tormenta',
    snow: 'Nieve',
    fog: 'Niebla'
  }
  return labels[condition] || condition
}

const formatHour = (timeString) => {
  const date = new Date(timeString)
  return format(date, 'HH:mm', { locale: es })
}

const formatLastUpdate = (date) => {
  return formatDistanceToNow(date, { addSuffix: true, locale: es })
}

const getIrrigationImpactVariant = () => {
  const temp = props.currentWeather.temperature
  const humidity = props.currentWeather.humidity

  if (temp > 30 || humidity < 30) return 'danger'
  if (temp > 25 || humidity < 50) return 'warning'
  return 'success'
}

const getIrrigationImpactLabel = () => {
  const temp = props.currentWeather.temperature
  const humidity = props.currentWeather.humidity

  if (temp > 30 || humidity < 30) return 'Aumentar'
  if (temp > 25 || humidity < 50) return 'Normal'
  return 'Reducir'
}

const getFrostRiskVariant = () => {
  const temp = props.currentWeather.temperature
  if (temp < 0) return 'danger'
  if (temp < 5) return 'warning'
  return 'success'
}

const getFrostRiskLabel = () => {
  const temp = props.currentWeather.temperature
  if (temp < 0) return 'Alto'
  if (temp < 5) return 'Moderado'
  return 'Bajo'
}

const getDroughtRiskVariant = () => {
  const humidity = props.currentWeather.humidity
  const temp = props.currentWeather.temperature

  if (humidity < 20 || temp > 35) return 'danger'
  if (humidity < 40 || temp > 30) return 'warning'
  return 'success'
}

const getDroughtRiskLabel = () => {
  const humidity = props.currentWeather.humidity
  const temp = props.currentWeather.temperature

  if (humidity < 20 || temp > 35) return 'Crítico'
  if (humidity < 40 || temp > 30) return 'Alto'
  return 'Bajo'
}

const handleCardClick = () => {
  emit('click', props.currentWeather)
}

const handleViewForecast = () => {
  emit('view-forecast')
}

const handleRefresh = async () => {
  loading.value = true
  try {
    await emit('refresh')
  } finally {
    loading.value = false
  }
}

const handleViewDetails = () => {
  emit('view-details', props.currentWeather)
}
</script>

<style lang="scss" scoped>
.weather-widget {
  height: 100%;
}

.weather-header-actions {
  display: flex;
  gap: 0.25rem;
}

.weather-content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.main-weather {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 0.75rem;
  color: white;
}

.weather-icon {
  flex-shrink: 0;

  :deep(svg) {
    width: 48px;
    height: 48px;
    color: white;
  }
}

.weather-main-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.temperature {
  display: flex;
  align-items: baseline;
  gap: 0.25rem;
}

.temp-value {
  font-size: 2.5rem;
  font-weight: 300;
  line-height: 1;
}

.temp-unit {
  font-size: 1.25rem;
  font-weight: 400;
}

.weather-condition {
  font-size: 1.125rem;
  font-weight: 500;
}

.feels-like {
  font-size: 0.875rem;
  opacity: 0.9;
}

.weather-metrics {
  padding: 1rem;
  background-color: rgba(108, 117, 125, 0.05);
  border-radius: 0.5rem;
  border: 1px solid rgba(108, 117, 125, 0.1);
}

.metric-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.metric-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.metric-icon {
  color: #6c757d;
  flex-shrink: 0;
}

.metric-info {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.metric-label {
  font-size: 0.75rem;
  color: #6c757d;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.metric-value {
  font-size: 0.875rem;
  font-weight: 600;
  color: #495057;
}

.section-title {
  margin: 0 0 1rem 0;
  font-size: 1rem;
  font-weight: 600;
  color: #495057;
}

.hourly-forecast {
  padding: 1rem;
  background-color: rgba(0, 123, 255, 0.05);
  border-radius: 0.5rem;
  border: 1px solid rgba(0, 123, 255, 0.1);
}

.hourly-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(60px, 1fr));
  gap: 0.75rem;
}

.hour-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
  padding: 0.5rem;
  background-color: rgba(255, 255, 255, 0.8);
  border-radius: 0.375rem;
  text-align: center;
}

.hour-time {
  font-size: 0.75rem;
  color: #6c757d;
  font-weight: 500;
}

.hour-icon {
  :deep(svg) {
    width: 24px;
    height: 24px;
    color: #495057;
  }
}

.hour-temp {
  font-size: 0.875rem;
  font-weight: 600;
  color: #495057;
}

.hour-rain {
  font-size: 0.75rem;
  color: #007bff;
  font-weight: 500;
}

.weather-alerts {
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

.agricultural-info {
  padding: 1rem;
  background-color: rgba(40, 167, 69, 0.05);
  border-radius: 0.5rem;
  border: 1px solid rgba(40, 167, 69, 0.1);
}

.impact-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.impact-item {
  display: flex;
  justify-content: center;
}

.subsection-title {
  margin: 0 0 0.5rem 0;
  font-size: 0.875rem;
  font-weight: 600;
  color: #495057;
}

.recommendations-list {
  margin: 0;
  padding-left: 1rem;
  list-style: none;
}

.recommendation-item {
  font-size: 0.875rem;
  color: #495057;
  margin-bottom: 0.25rem;

  &::before {
    content: "•";
    color: #28a745;
    font-weight: bold;
    margin-right: 0.5rem;
  }
}

.weather-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 1rem;
  border-top: 1px solid #dee2e6;
}

.last-update {
  font-size: 0.75rem;
  color: #6c757d;
}

.weather-actions {
  display: flex;
  gap: 0.5rem;
}

.rotating {
  animation: rotate 1s linear infinite;
}

@keyframes rotate {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

// Dark theme support
@media (prefers-color-scheme: dark) {
  .main-weather {
    background: linear-gradient(135deg, #4c63d2 0%, #5a4fcf 100%);
  }

  .weather-metrics {
    background-color: rgba(108, 117, 125, 0.1);
    border-color: rgba(108, 117, 125, 0.2);
  }

  .metric-label {
    color: #adb5bd;
  }

  .metric-value {
    color: #e9ecef;
  }

  .section-title {
    color: #e9ecef;
  }

  .hourly-forecast {
    background-color: rgba(0, 123, 255, 0.1);
    border-color: rgba(0, 123, 255, 0.2);
  }

  .hour-item {
    background-color: rgba(52, 58, 64, 0.8);
  }

  .hour-time {
    color: #adb5bd;
  }

  .hour-icon {
    :deep(svg) {
      color: #e9ecef;
    }
  }

  .hour-temp {
    color: #e9ecef;
  }

  .weather-alerts {
    background-color: rgba(220, 53, 69, 0.1);
    border-color: rgba(220, 53, 69, 0.2);
  }

  .agricultural-info {
    background-color: rgba(40, 167, 69, 0.1);
    border-color: rgba(40, 167, 69, 0.2);
  }

  .subsection-title {
    color: #e9ecef;
  }

  .recommendation-item {
    color: #e9ecef;
  }

  .weather-footer {
    border-top-color: #495057;
  }

  .last-update {
    color: #adb5bd;
  }
}
</style>