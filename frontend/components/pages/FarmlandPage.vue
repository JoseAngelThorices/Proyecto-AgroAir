<template>
  <div>
    <div class="map-page mobile-layout">
      <!-- ===================== MAPA ===================== -->
      <div class="top-section">
        <div class="map-container">
          <!-- Indicador de centrado del mapa -->
          <div v-if="isMapCentering" class="map-centering-indicator">
            <div class="centering-spinner"></div>
            <span>Centrando mapa...</span>
          </div>

          <HybridMap
            ref="mapRef"
            :zoom="currentZoom"
            :center="mapCenter"
            :options="mapOptions"
            :zones="zones"
            :current-zoom="currentZoom"
            :min-zoom-for-labels="minZoomForLabels"
            :show-control="showControl"
            :zone-yesterday-volumes="zoneYesterdayVolumes"
            :force-leaflet="false"
            @map-ready="handleMapReady"
            @zone-click="IndicatorLink"
            style="width: 100%; height: 100%;">
          </HybridMap>
        </div>
      </div>

      <!-- ===================== PARTE INFERIOR ===================== -->
      <div class="bottom-section">

        <!-- BOTONES CONTROL / EFICIENCIA -->
        <div class="button-row">
          <button class="bottom-btn" :class="{ active: showControl }" @click="showControlSection">Control</button>
          <button class="bottom-btn" :class="{ active: !showControl }" @click="showEficienciaSection">Eficiencia</button>
        </div>

        <!-- ===================== SECCIÓN CONTROL ===================== -->
        <div v-if="showControl" class="charts-placeholder improved-charts-placeholder">
          <div class="ratio-title improved-ratio-title">
            <span class="highlight">Leyenda</span>
          </div>

          <div class="legend-with-camera">
            <div class="color-legend improved-color-legend">
              <div class="legend-item"><span class="legend-color legend-optimo"></span>Se regó ayer (m³/ha/día)</div>
              <div class="legend-item"><span class="legend-color legend-sindatos"></span>No se regó ayer</div>
              <div class="legend-item"><span class="legend-color legend-deficit"></span>No hay datos</div>
            </div>
          </div>

          <!-- Placeholder para mantener la estructura condicional (el indicador ahora está en el mapa) -->
          <div v-if="loading.weeklyBar || loading.control" style="display: none;"></div>

          <!-- Sin sensores -->
          <div v-else-if="noIrrigationNodesAssociated" class="no-data-message">
            <div class="no-data-icon">⚠️</div>
            <div class="no-data-text">
              <h3>No hay sensores de riego asociados</h3>
              <p>Para mostrar los datos de control, es necesario que existan nodos con sensores de tipo '{{ DISPLAY_IRRIGATION_SENSOR_TYPES.join("', '") }}' asociados a las zonas de esta finca.</p>
            </div>
          </div>

          <!-- Barras semanales -->
          <div v-else-if="weeklyIrrigationByZone.length && !loading.control && irrigationColorsCalculated" class="zones-container">
            <div v-for="zoneInfo in weeklyIrrigationByZone" :key="zoneInfo.zoneId" class="zone-irrigation-section">
              <div class="zone-title">Llave {{ zoneInfo.zoneIdMapa }}</div>
              <div class="weekly-irrigation-bar">
                <div
                  v-for="(day, idx) in zoneInfo.zoneData"
                  :key="idx"
                  class="week-bar-day"
                  :title="`${day.label}: ${day.actualVolume || day.value || 0}L`">
                  <div
                    class="week-bar-color"
                    :style="{
                      background: day.color,
                      height: day.normalizedHeight + 'px'
                    }"></div>
                  <div class="week-bar-label">{{ day.label }}</div>
                </div>
              </div>
            </div>
          </div>

          <!-- Reintento -->
          <div v-else-if="!loading.weeklyBar && !loading.control && hasNecessaryDataForControl()" class="loading-bar-spinner">
            <div class="spinner"></div>
            <div class="loading-text">Reintentando carga de datos...</div>
            <button
              @click="retryDataLoad()"
              class="retry-button"
              style="margin-top: 10px; padding: 8px 16px; background: #2563eb; color: white; border: none; border-radius: 6px; cursor: pointer;">
              Reintentar
            </button>
          </div>
        </div>

        <!-- ===================== SECCIÓN EFICIENCIA ===================== -->
        <div v-else class="charts-placeholder improved-charts-placeholder">

          <!-- === HIDROPÓNICO === -->
          <div v-if="hasHydroponicSensors" class="ratio-title improved-sratio-title main-hydroponic-title">
            <span class="highlight">Drenaje Hidropónico</span>
          </div>

          <!-- HOY -->
          <div v-if="hasHydroponicSensors" class="ratio-title improved-ratio-title hoy-subtitle">
            <span class="highlight">Hoy - Datos en tiempo real</span>
          </div>
          <div v-if="hasHydroponicSensors" class="gauge-container hoy-container">
            <div class="gauge-item">
              <div v-if="!eficienciaHoyHydroponicGaugeOptions && !hoyEfficiencyMessage" class="loading-bar-spinner">
                <div class="spinner"></div>
                <div class="loading-text">Cargando porcentaje de drenaje...</div>
              </div>
              <div v-else-if="hoyEfficiencyMessage" class="no-data-message">
                <div class="no-data-icon">!</div>
                <div class="no-data-text">
                  <h3>Datos no disponibles</h3>
                  <p>{{ hoyEfficiencyMessage }}</p>
                </div>
              </div>
              <v-chart
                v-else
                ref="eficienciaHoyHydroponicChart"
                :option="eficienciaHoyHydroponicGaugeOptions"
                autoresize
                :init-options="{renderer: 'canvas'}"
                style="height: 120px; width: 100%;"
                class="chart-container" />
            </div>
          </div>

          <!-- AYER -->
          <div v-if="hasHydroponicSensors" class="ratio-title improved-ratio-title ayer-subtitle">
            <span class="highlight">Ayer</span>
          </div>
          <div v-if="hasHydroponicSensors" class="gauge-container ayer-container">
            <div class="gauge-item">
              <div v-if="!eficienciaAyerHydroponicGaugeOptions" class="loading-bar-spinner">
                <div class="spinner"></div>
                <div class="loading-text">Cargando porcentaje de drenaje...</div>
              </div>
              <v-chart
                v-else
                ref="eficienciaAyerHydroponicChart"
                :option="eficienciaAyerHydroponicGaugeOptions"
                autoresize
                :init-options="{renderer: 'canvas'}"
                style="height: 120px; width: 100%;"
                class="chart-container" />
            </div>
          </div>

          <!-- ÚLTIMOS 7 DÍAS -->
          <div v-if="hasHydroponicSensors" class="ratio-title improved-ratio-title semanas-subtitle">
            <span class="highlight">Últimos 7 días</span>
          </div>

          <!-- === GAUGES HIDROPÓNICOS === -->
          <div v-if="hasHydroponicSensors" class="gauge-container semanas-container">
            <!-- Gauge 1: Porcentaje de drenaje -->
            <div class="gauge-item">
              <div v-if="!eficienciaGaugeOptions" class="loading-bar-spinner">
                <div class="spinner"></div>
                <div class="loading-text">Cargando porcentaje de drenaje...</div>
              </div>
              <v-chart
                v-else
                ref="eficienciaGaugeChart"
                :option="eficienciaGaugeOptions"
                autoresize
                :init-options="{renderer: 'canvas'}"
                style="height: 120px; width: 100%;"
                class="chart-container" />
            </div>

            <!-- Gauge 2: Drenaje Recomendado -->
            <div class="gauge-item">
              <div v-if="!eficienciaRecommendedGaugeOptions" class="loading-bar-spinner">
                <div class="spinner"></div>
                <div class="loading-text">Cargando drenaje recomendado...</div>
              </div>
              <v-chart
                v-else
                ref="eficienciaRecommendedChart"
                :option="eficienciaRecommendedGaugeOptions"
                autoresize
                :init-options="{renderer: 'canvas'}"
                style="height: 120px; width: 100%;"
                class="chart-container" />
            </div>
          </div>

          <!-- === NO HIDROPÓNICO (EFICIENCIA PARCELA) === -->
          <div v-else>
            <div class="ratio-title improved-ratio-title semanas-title">
              <span class="highlight">Últimos 7 días</span>
            </div>
            <div class="gauge-container semanas-container">
              <div class="gauge-item">
                <div v-if="!eficienciaGaugeOptions" class="loading-bar-spinner">
                  <div class="spinner"></div>
                  <div class="loading-text">Cargando eficiencia parcela...</div>
                </div>
                <v-chart
                  v-else
                  ref="eficienciaGaugeChart"
                  :option="eficienciaGaugeOptions"
                  autoresize
                  :init-options="{renderer: 'canvas'}"
                  style="height: 120px; width: 100%;"
                  class="chart-container" />
              </div>
              <div class="gauge-item">
                <div v-if="!eficienciaRecommendedGaugeOptions" class="loading-bar-spinner">
                  <div class="spinner"></div>
                  <div class="loading-text">Cargando eficiencia recomendada...</div>
                </div>
                <v-chart
                  v-else
                  ref="eficienciaRecommendedChart"
                  :option="eficienciaRecommendedGaugeOptions"
                  autoresize
                  :init-options="{renderer: 'canvas'}"
                  style="height: 120px; width: 100%;"
                  class="chart-container" />
              </div>
            </div>
          </div>
        </div> 
      </div> 
    </div> 
  </div>
</template>

<script setup>
import { Riego4Gauge, Riego4GaugeHidro, RiegoGauge, RiegoGaugeHidro } from '@/components/charts/config/irrigationConfig'
import { CustomChart, GaugeChart } from 'echarts/charts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import VChart from 'vue-echarts'
import { useRouter } from 'vue-router'
import DataService from '../../services/data'
import { useFarmlandsStore } from '../../stores/farmlands'
import HybridMap from '../maps/HybridMap.vue'

// ====== ZOOM FIJO PARA TODAS LAS FINCAS ======
const FIXED_ZOOM_DESKTOP = 17
const FIXED_ZOOM_MOBILE  = 17
const getFixedZoom = () => (window.innerWidth < 768 ? FIXED_ZOOM_MOBILE : FIXED_ZOOM_DESKTOP)

// Register ECharts components
use([GaugeChart, CustomChart, CanvasRenderer ])

const COLORS = {
  IRRIGATED: '#4caf50',
  NOT_IRRIGATED: '#ff0000',
  NO_DATA: '#ff9800',
  DEFAULT: '#ff0000',
  DEFAULT_POLYGON: '#ce93d8',
  DEFAULT_STROKE: '#8e24aa'
}

const CONFIG = {
  IRRIGATION_THRESHOLD: 1,
  RETRY_TIMEOUT: 2000,
  MAX_FIT_BOUNDS_RETRIES: 3,
  DEFAULT_EFFICIENCY: 65,
  DEFAULT_AGROAIR: 55
}

const IRRIGATION_SENSOR_TYPES = [
  'spraying-irrigation',
  'irrigation-community',
  'volumen_hydroponic'
]

const DISPLAY_IRRIGATION_SENSOR_TYPES = [
  'spraying-irrigation',
  'irrigation-community'
]

const isIrrigationSensor = (sensorType) => {
  return IRRIGATION_SENSOR_TYPES.includes(sensorType)
}

const isDisplayIrrigationSensor = (sensorType) => {
  return DISPLAY_IRRIGATION_SENSOR_TYPES.includes(sensorType)
}

const isIrrigationMeasure = (measureCode) => {
  return DISPLAY_IRRIGATION_SENSOR_TYPES.includes(measureCode)
}

const MAP_CONFIG = {
  options: {
    mapTypeId: 'satellite',
    mapTypeControl: false,
    streetViewControl: false,
    fullscreenControl: false,
    zoomControl: false,  // Ocultar los botones de zoom (+/-)
    scaleControl: true,  // Mostrar la escala del mapa
    rotateControl: false  // Ocultar el control de rotación para mantener consistencia
  },
  polygonOptions: {
    strokeColor: COLORS.DEFAULT_STROKE,
    strokeOpacity: 0.8,
    strokeWeight: 2,
    fillColor: COLORS.DEFAULT_POLYGON,
    fillOpacity: 0.35
  }
}

class DateUtils {
  constructor() {
    this.cache = new Map()
  }

  getWeekDates() {
    const cacheKey = 'weekDates'
    if (this.cache.has(cacheKey)) {
      return this.cache.get(cacheKey)
    }

    const today = new Date()
    const dates = []

    for (let i = 7; i >= 1; i--) {
      const date = new Date(today.getFullYear(), today.getMonth(), today.getDate() - i)
      dates.push(date)
    }

    this.cache.set(cacheKey, dates)
    return dates
  }

  formatDateKey(date) {
    const timestamp = date.getTime()
    if (this.cache.has(timestamp)) {
      return this.cache.get(timestamp)
    }

    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const formatted = `${year}-${month}-${day}`

    this.cache.set(timestamp, formatted)
    return formatted
  }

  getYesterdayKey() {
    const cacheKey = 'yesterday'
    if (this.cache.has(cacheKey)) {
      return this.cache.get(cacheKey)
    }

    const yesterday = new Date()
    yesterday.setDate(yesterday.getDate() - 1)
    const key = this.formatDateKey(yesterday)
    this.cache.set(cacheKey, key)
    return key
  }

  getTodayMidnight() {
    const today = new Date()
    return new Date(today.getFullYear(), today.getMonth(), today.getDate(), 0, 0, 0)
  }

  clearCache() {
    this.cache.clear()
  }
}

class IrrigationDataManager {
  constructor(colors, threshold) {
    this.colors = colors
    this.threshold = threshold
    this.cache = new Map()
  }

  getIrrigationStatus(dayData) {
    if (dayData && dayData.irrigation_applied !== undefined && dayData.irrigation_applied !== null) {
      const value = +dayData.irrigation_applied
      return {
        color: value > 0 ? this.colors.IRRIGATED : this.colors.NOT_IRRIGATED,
        value
      }
    }
    return { color: this.colors.NO_DATA, value: null }
  }

  findDayData(data, targetDate) {
    return data.find(d => {
      const dDate = d.created_on || d.date
      if (!dDate) return false
      const dObj = new Date(dDate)
      return dObj.getFullYear() === targetDate.getFullYear() &&
             dObj.getMonth() === targetDate.getMonth() &&
             dObj.getDate() === targetDate.getDate()
    })
  }

  processZoneIrrigationData(zoneData, weekDates) {
    const cacheKey = `zone_${JSON.stringify(zoneData)}_${weekDates.length}`
    if (this.cache.has(cacheKey)) {
      return this.cache.get(cacheKey)
    }

    const results = []
    let totalWeekVolume = 0

    weekDates.forEach(date => {
      const dayData = this.findDayData(zoneData, date)
      const { color, value } = this.getIrrigationStatus(dayData)
      const label = date.toLocaleDateString('es-ES', { weekday: 'short' })

      results.push({
        label,
        color,
        value,
        date: date,
        dayData: dayData
      })

      if (value) totalWeekVolume += value
    })

    const result = { results, totalWeekVolume }
    this.cache.set(cacheKey, result)
    return result
  }

  getColorForStatus(status) {
    if (!status || status.irrigated === null || status.irrigated === undefined) {
      return this.colors.NO_DATA
    }
    return status.irrigated ? this.colors.IRRIGATED : this.colors.NOT_IRRIGATED
  }

  clearCache() {
    this.cache.clear()
  }
}

class SensorDataManager {
  constructor(colors, threshold, farmlandsStore) {
    this.colors = colors
    this.threshold = threshold
    this.farmlandsStore = farmlandsStore
  }

  findClosestDataPoint(dataPoints, targetTimestamp) {
    if (!dataPoints || dataPoints.length === 0) return null

    const targetDate = new Date(targetTimestamp * 1000)
    const dayStart = new Date(targetDate.getFullYear(), targetDate.getMonth(), targetDate.getDate()).getTime() / 1000
    const dayEnd = dayStart + 86400

    const dayPoints = dataPoints.filter(point => {
      const pointTimestamp = point.value[0]
      return pointTimestamp >= dayStart && pointTimestamp < dayEnd
    })

    let selectedPoint = null
    if (dayPoints.length === 0) {
      let closestPoint = null
      let minDiff = Infinity

      dataPoints.forEach(point => {
        const diff = Math.abs(point.value[0] - targetTimestamp)
        if (diff < minDiff) {
          minDiff = diff
          closestPoint = point
        }
      })

      if (closestPoint && minDiff <= 86400) {
        return closestPoint
      }

      return null
    }

    if (dayPoints.length > 1) {
      const targetHour = dayStart + (23 * 3600)
      const evening = dayStart + (20 * 3600)

      const eveningPoints = dayPoints.filter(point => point.value[0] >= evening)

      if (eveningPoints.length > 0) {
        selectedPoint = eveningPoints.reduce((closest, current) => {
          const closestDiff = Math.abs(closest.value[0] - targetHour)
          const currentDiff = Math.abs(current.value[0] - targetHour)
          return currentDiff < closestDiff ? current : closest
        })
      } else {
        selectedPoint = dayPoints.reduce((latest, current) => {
          return current.value[0] > latest.value[0] ? current : latest
        })
      }
    } else {
      selectedPoint = dayPoints[0]
    }

    return dayPoints.length > 1
      ? { value: [targetTimestamp, selectedPoint.value[1]] }
      : selectedPoint
  }

  calculateDayIrrigationStatus(sensorsData, nodeIds, targetDate) {
    if (!sensorsData || !sensorsData.measures) {
      return { irrigated: null, color: this.colors.NO_DATA, volume: 0 }
    }

    let nodeIdToName = {}
    const nodes = this.farmlandsStore?.nodes || []
    nodes.forEach(node => {
      nodeIdToName[node.id] = node.name ? node.name.trim().toLowerCase() : ''
    })

    const nodeNames = (nodeIds || []).map(id => nodeIdToName[id]).filter(Boolean)

    if (!nodeNames.length) {
      return { irrigated: false, color: this.colors.NOT_IRRIGATED, volume: 0 }
    }

    const targetTimestamp = Math.floor(targetDate.getTime() / 1000)
    let totalVolume = 0
    let hasData = false

    sensorsData.measures.forEach(measure => {
      if (isIrrigationMeasure(measure.code)) {
        measure.series.forEach(series => {
          const serieName = series.name ? series.name.trim().toLowerCase() : ''
          const matchesNode = nodeNames.some(n => n && serieName && serieName.includes(n.split(' ')[0]))

          if (!matchesNode) return

          const dayData = this.findClosestDataPoint(series.data, targetTimestamp)
          let volume = 0
          if (dayData && dayData.value && dayData.value[1] !== undefined && dayData.value[1] !== null) {
            volume = dayData.value[1] || 0
            totalVolume += volume
            hasData = true
          }
        })
      }
    })

    if (!hasData) {
      return { irrigated: null, color: this.colors.NO_DATA, volume: 0 }
    }

    const irrigated = totalVolume > this.threshold
    const color = irrigated ? this.colors.IRRIGATED : this.colors.NOT_IRRIGATED

    return { irrigated, color, volume: totalVolume }
  }
}

class LoadingStateManager {
  constructor() {
    this.state = {
      weeklyBar: false,
      data: false,
      control: false
    }
  }

  setLoading(key, value) {
    this.state[key] = value
  }

  isLoading(key) {
    return this.state[key]
  }

  reset() {
    Object.keys(this.state).forEach(key => {
      this.state[key] = false
    })
  }
}

/**
 * Sistema de caché mejorado con TTL y gestión de expiración
 */
class CacheManager {
  constructor(defaultTTL = 5 * 60 * 1000) { // 5 minutos por defecto
    this.cache = new Map()
    this.defaultTTL = defaultTTL
  }

  /**
   * Guarda datos en caché con TTL
   */
  set(key, data, ttl = null) {
    const expiresAt = Date.now() + (ttl || this.defaultTTL)
    this.cache.set(key, {
      data,
      expiresAt,
      timestamp: Date.now()
    })
  }

  /**
   * Obtiene datos de caché si no han expirado
   */
  get(key) {
    const entry = this.cache.get(key)
    if (!entry) return null

    if (Date.now() > entry.expiresAt) {
      this.cache.delete(key)
      return null
    }

    return entry.data
  }

  /**
   * Verifica si existe una entrada válida
   */
  has(key) {
    return this.get(key) !== null
  }

  /**
   * Invalida una entrada específica
   */
  invalidate(key) {
    this.cache.delete(key)
  }

  /**
   * Invalida entradas que coincidan con un patrón
   */
  invalidatePattern(pattern) {
    const regex = new RegExp(pattern)
    for (const key of this.cache.keys()) {
      if (regex.test(key)) {
        this.cache.delete(key)
      }
    }
  }

  /**
   * Limpia todo el caché
   */
  clear() {
    this.cache.clear()
  }

  /**
   * Limpia solo entradas expiradas
   */
  cleanExpired() {
    const now = Date.now()
    for (const [key, entry] of this.cache.entries()) {
      if (now > entry.expiresAt) {
        this.cache.delete(key)
      }
    }
  }
}

/**
 * Orquestador central para la carga de datos
 * Coordina todas las operaciones de carga evitando duplicaciones y race conditions
 */
class DataLoadingOrchestrator {
  constructor(options = {}) {
    this.loadingManager = options.loadingManager
    this.cacheManager = new CacheManager(options.cacheTTL || 5 * 60 * 1000)
    this.pendingRequests = new Map()
    this.abortControllers = new Map()
    this.maxRetries = options.maxRetries || 3
    this.retryDelay = options.retryDelay || 1000
    this.requestTimeout = options.requestTimeout || 30000
  }

  /**
   * Genera clave de caché para sensores
   */
  getSensorsCacheKey(params) {
    return `sensors_${JSON.stringify(params)}`
  }

  /**
   * Carga datos de sensores con caché, deduplicación y retry
   */
  async loadSensorsData(params, fetcher, options = {}) {
    const cacheKey = this.getSensorsCacheKey(params)
    
    // 1. Verificar caché ANTES de activar loading
    if (!options.forceRefresh) {
      const cached = this.cacheManager.get(cacheKey)
      if (cached) {
        return cached
      }
    }

    // 2. Verificar si ya hay un request en curso (deduplicación)
    if (this.pendingRequests.has(cacheKey)) {
      return this.pendingRequests.get(cacheKey)
    }

    // 3. Activar loading states
    this.loadingManager?.setLoading('control', true)
    this.loadingManager?.setLoading('weeklyBar', true)

    // 4. Crear promise de carga con retry
    const loadPromise = this._executeLoadWithRetry(
      fetcher,
      params,
      cacheKey,
      options
    )

    // 5. Guardar promise para deduplicación
    this.pendingRequests.set(cacheKey, loadPromise)

    try {
      const result = await loadPromise
      
      // 6. Guardar en caché
      this.cacheManager.set(cacheKey, result, options.cacheTTL)
      
      return result
    } finally {
      // 7. Limpiar estado
      this.pendingRequests.delete(cacheKey)
      this.abortControllers.delete(cacheKey)
      
      // 8. Desactivar loading states
      this.loadingManager?.setLoading('control', false)
      this.loadingManager?.setLoading('weeklyBar', false)
    }
  }

  /**
   * Ejecuta la carga con retry y timeout
   */
  async _executeLoadWithRetry(fetcher, params, cacheKey, options, attempt = 1) {
    try {
      // Crear AbortController para timeout
      const controller = new AbortController()
      this.abortControllers.set(cacheKey, controller)

      // Timeout
      const timeoutId = setTimeout(() => {
        controller.abort()
      }, this.requestTimeout)

      try {
        const result = await fetcher(params, controller.signal)
        clearTimeout(timeoutId)
        return result
      } catch (error) {
        clearTimeout(timeoutId)
        
        // Si fue abortado, lanzar error
        if (error.name === 'AbortError') {
          throw new Error('Request timeout')
        }
        
        throw error
      }
    } catch (error) {
      // Retry logic
      if (attempt < this.maxRetries) {
        await this._delay(this.retryDelay * attempt) // Backoff exponencial
        return this._executeLoadWithRetry(fetcher, params, cacheKey, options, attempt + 1)
      }
      
      throw error
    }
  }

  /**
   * Cancela todos los requests pendientes
   */
  cancelAllRequests() {
    for (const controller of this.abortControllers.values()) {
      controller.abort()
    }
    this.abortControllers.clear()
    this.pendingRequests.clear()
  }

  /**
   * Invalida caché de una finca específica
   */
  invalidateFarmlandCache(farmlandId) {
    if (farmlandId) {
      this.cacheManager.invalidatePattern(`sensors_.*${farmlandId}`)
    }
  }

  /**
   * Reset completo
   */
  reset() {
    this.cancelAllRequests()
    this.cacheManager.clear()
  }

  /**
   * Delay helper para retry
   */
  _delay(ms) {
    return new Promise(resolve => setTimeout(resolve, ms))
  }
}

// Component setup
const farmlandsStore = useFarmlandsStore()
const router = useRouter()

// Reactive data
const preserveScrollPosition = ref(true)
const initialScrollPosition = ref(0)
const isInitialLoad = ref(true)
const isMapCentering = ref(false)
const fitBoundsTimeout = ref(null)
const lastFitBoundsCall = ref(0)
const currentZoom = ref(getFixedZoom())
const minZoomForLabels = ref(18)

const mapOptions = reactive(MAP_CONFIG.options)
const polygonOptions = reactive(MAP_CONFIG.polygonOptions)

const weeklyIrrigation = ref([])
const weeklyIrrigationByZone = ref([])
const weeklyData = ref([])
const weeklyBarMaxValue = ref(0) // Valor máximo global para normalizar alturas
const showControl = ref(true)

const loadingManager = reactive(new LoadingStateManager())
const dateUtils = reactive(new DateUtils())
const irrigationManager = reactive(new IrrigationDataManager(COLORS, CONFIG.IRRIGATION_THRESHOLD))
const sensorManager = new SensorDataManager(COLORS, CONFIG.IRRIGATION_THRESHOLD, farmlandsStore)

// Inicializar el orquestador de carga de datos
const dataOrchestrator = new DataLoadingOrchestrator({
  loadingManager: loadingManager,
  cacheTTL: 5 * 60 * 1000, // 5 minutos
  maxRetries: 3,
  retryDelay: 1000,
  requestTimeout: 30000
})

const eficienciaGaugeOptions = ref(null)
const eficienciaRecommendedGaugeOptions = ref(null)
const eficienciaAyerHydroponicGaugeOptions = ref(null)
const eficienciaHoyHydroponicGaugeOptions = ref(null)
const hoyEfficiencyMessage = ref(null)
const irrigationData = ref([])
const hydroponicEfficiencyData = ref(null)

const localZones = ref([])
const sensorsDataRequested = ref(false)
const sensorsData = ref(null)
const sensorsDataPromise = ref(null)
const sensorsDataLastRequestKey = ref(null)

// Stable stringify that sorts object keys so identical payloads produce same key
function stableStringify(obj) {
  if (obj === null || typeof obj !== 'object') return JSON.stringify(obj)
  if (Array.isArray(obj)) return '[' + obj.map(stableStringify).join(',') + ']'
  const keys = Object.keys(obj).sort()
  return '{' + keys.map(k => JSON.stringify(k) + ':' + stableStringify(obj[k])).join(',') + '}'
}

/**
 * Helper function para crear una función con debounce
 * @param {Function} fn - Función a ejecutar con debounce
 * @param {number} delay - Delay en milisegundos
 * @returns {Function} Función con debounce aplicado
 */
function createDebounce(fn, delay = 300) {
  let timeoutId = null
  return function(...args) {
    if (timeoutId) clearTimeout(timeoutId)
    timeoutId = setTimeout(() => {
      fn.apply(this, args)
    }, delay)
  }
}

function normalizeSensorResponse(response) {
  // normalize into object with .measures array
  if (!response) return null
  const data = response.data ?? response
  if (!data) return null

  if (Array.isArray(data)) {
    return { measures: data }
  }

  if (data.measures && Array.isArray(data.measures)) {
    return data
  }

  // Some backends return { measures: [...], meta: ... } or nested structures
  // Try to find measures property anywhere shallow
  if (data.measures) {
    return { measures: data.measures }
  }

  // If data has sensors or series, wrap accordingly
  if (data.series || data.sensors) {
    return { measures: data.series || data.sensors }
  }

  // Fallback: return as empty measures
  return { measures: [] }
}
const zoneIrrigationStatus = ref({})
const noIrrigationNodesAssociated = ref(false)
const irrigationColorsCalculated = ref(false)
const zoneYesterdayVolumes = ref({})

const showNotification = ref(false)
const notificationType = ref('info')
const notificationTitle = ref('')
const notificationMessage = ref('')

const mapRef = ref(null)

// Computed properties
const farmland = computed(() => farmlandsStore.selectedFarmland)
const zones = computed(() => {
  const storeZones = farmlandsStore.zones || []
  const result = localZones.value.length > 0 ? localZones.value : storeZones
  result.forEach(zone => {
  })
  return result
})
const groups = computed(() => farmlandsStore.groups)
const hasZones = computed(() => zones.value && zones.value.length > 0)
const debugMarkerIcon = computed(() => ({
  url: 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><circle cx="20" cy="20" r="18" fill="red" stroke="black" stroke-width="4"/><text x="20" y="25" text-anchor="middle" fill="white" font-family="Arial" font-size="16" font-weight="bold">X</text></svg>'),
  scaledSize: { width: 40, height: 40 },
  anchor: { x: 20, y: 20 }
}))
const loading = computed(() => loadingManager.state)
const hasHydroponicSensors = computed(() => {
  const nodes = farmlandsStore.nodes || []
  return nodes.some(node =>
    node.sensors && node.sensors.some(sensor =>
      sensor.sensor_type === 'volumen_hydroponic'
    )
  )
})
const mapCenter = computed(() => {
  const currentZones = zones.value
  if (currentZones && currentZones.length > 0) {
    // Calcular el centro promedio de todas las zonas
    let totalLat = 0
    let totalLng = 0
    let validZones = 0

    currentZones.forEach(zone => {
      if (checkZoneCoordinates(zone)) {
        const center = getZoneCenter(zone)
        totalLat += center.lat
        totalLng += center.lng
        validZones++
      }
    })

    if (validZones > 0) {
      return {
        lat: totalLat / validZones,
        lng: totalLng / validZones
      }
    }
  }

  // Centro por defecto (España)
  return { lat: 41, lng: -4 }
})

// Lifecycle hooks
onMounted(() => {
  initializeComponent()
})

onBeforeUnmount(() => {
  
  // Cancelar requests pendientes
  dataOrchestrator.cancelAllRequests()
  
  // Limpiar timeouts
  clearTimeout(fitBoundsTimeout.value)
  
  // Limpiar cachés
  dateUtils.clearCache()
  irrigationManager.clearCache()
  
  // Limpiar orchestrator
  dataOrchestrator.reset()
})

// Watchers
/**
 * Maneja cambios en los nodos de la finca
 * Verifica si hay sensores de riego y carga datos si es necesario
 */
function handleNodesChange(newNodes, oldNodes) {

  // Guards: No procesar si no hay nodos o no estamos en modo control
  if (!newNodes || newNodes.length === 0) {
    return
  }

  if (!showControl.value) {
    return
  }

  // Evitar procesar si ya hay datos cargados (a menos que sea un cambio significativo de nodos)
  if (sensorsDataRequested.value && sensorsDataPromise.value) {
    return
  }

  // Verificar si hay sensores de riego
  const hasIrrigationSensors = checkForIrrigationSensors(newNodes)

  if (hasIrrigationSensors) {
    requestSensorsData()
  } else {
    handleNoIrrigationNodes()
  }
}

// Crear versión con debounce para el watcher (evita múltiples ejecuciones rápidas)
const debouncedHandleNodesChange = createDebounce(handleNodesChange, 500)

watch(() => farmlandsStore.selectedFarmland, () => {
  handleFarmlandChange()
}, { immediate: true })

watch(zones, (newZones, oldZones) => {

  if (showControl.value) {
    adjustPaddingBasedOnZones(newZones || [])
  } else {
    applyStaticPadding()
  }

  const shouldCenter = shouldCenterMap(newZones || [], oldZones || [])

  if (shouldCenter) {
    nextTick(() => {
      const useAnimation = isInitialLoad.value || hasSignificantChange(newZones || [], oldZones || [])
      const forceUpdate = oldZones && oldZones.length > 0 && newZones && newZones.length !== oldZones.length

      debouncedFitBounds(useAnimation, isInitialLoad.value ? 300 : 100, forceUpdate)

      if (isInitialLoad.value) {
        setTimeout(() => {
          isInitialLoad.value = false
        }, 1000)
      }
    })
  } else {
  }
}, { immediate: true, deep: true })

watch(
  () => farmlandsStore.nodes,
  debouncedHandleNodesChange,
  { immediate: false } // La carga inicial se maneja en initializeComponent
)

watch(() => mapRef.value?.isReady, (ready) => {
  if (ready) {
    nextTick(() => {
      // Forzar re-render de zonas modificando localZones
      const temp = [...localZones.value]
      localZones.value = []
      nextTick(() => {
        localZones.value = temp
      })
    })
  }
}, { immediate: true })

watch(irrigationColorsCalculated, (newVal) => {
  if (newVal && zones.value && zones.value.length > 0) {
    nextTick(() => {
      refreshMapBounds()
    })
  }
})

// Watch for map-ready event from HybridMap component
const handleMapReady = (map) => {
  // Set a flag to indicate map is ready
  if (mapRef.value) {
    mapRef.value.isReady = true
  }
}

// Methods
async function initializeComponent() {
  const scrollPosition = preserveScrollPosition.value ? initialScrollPosition.value : 0

  loadingManager.setLoading('control', true)
  initialize()
  await loadFarmlandData()
  initializeLocalZones()

  if (showControl.value) {
    adjustPaddingBasedOnZones(zones.value)
  } else {
    applyStaticPadding()
  }

  nextTick(() => {
    if (preserveScrollPosition.value && scrollPosition >= 0) {
      window.scrollTo({ top: scrollPosition, behavior: 'auto' })
    }
  })

  await handleInitialNodeCheck()
  setupFallbackTimeout()
}

const handleInitialNodeCheck = async () => {
  const nodes = farmlandsStore.nodes
  
  if (nodes && nodes.length > 0) {
    const hasIrrigationSensors = checkForIrrigationSensors(nodes)

    if (hasIrrigationSensors) {
      await requestSensorsData()
    } else {
      handleNoIrrigationNodes()
    }
  }
}

const setupFallbackTimeout = () => {
  setTimeout(() => {
    // Only trigger fallback if there's no in-flight request and no data already
    if (!sensorsDataRequested.value && !sensorsDataPromise.value && !sensorsData.value && showControl.value && !noIrrigationNodesAssociated.value) {
      handleFallbackTimeout()
    }
  }, CONFIG.RETRY_TIMEOUT)
}

const handleFallbackTimeout = async () => {
  const currentNodes = farmlandsStore.nodes
  if (currentNodes && currentNodes.length > 0) {
    const hasIrrigationSensors = checkForIrrigationSensors(currentNodes)

    if (hasIrrigationSensors) {
      await requestSensorsData()
    } else {
      handleNoIrrigationNodes()
    }
  } else {
    loadingManager.setLoading('control', false)
  }
}

/**
 * Maneja el cambio de finca
 * Limpia datos, invalida caché y reinicializa todo
 */
function handleFarmlandChange() {
  
  // 1. Cancelar requests pendientes
  dataOrchestrator.cancelAllRequests()
  
  // 2. Invalidar caché de la finca anterior
  const previousFarmlandId = farmland.value?.id
  if (previousFarmlandId) {
    dataOrchestrator.invalidateFarmlandCache(previousFarmlandId)
  }
  
  // 3. Limpiar datos y resetear estado
  clearData()
  initialize()
  
  // 4. Cargar datos de la nueva finca
  loadFarmlandData()

  // 5. Manejar sección de control si es necesario
  nextTick(() => {
    if (hasNecessaryDataForControl() && showControl.value) {
      handleFarmlandControlSection()
    }
  })
}

const handleFarmlandControlSection = () => {
  const nodes = farmlandsStore.nodes || []
  const hasIrrigationSensors = checkForIrrigationSensors(nodes)

  if (hasIrrigationSensors) {
    loadingManager.setLoading('control', true)
    retryDataLoad()
  } else if (nodes.length > 0) {
    handleNoIrrigationNodes()
  }
}

const checkForIrrigationSensors = (nodes) => {
  return nodes.some(node =>
    node.sensors && node.sensors.some(sensor =>
      isDisplayIrrigationSensor(sensor.sensor_type)
    )
  )
}

const hasNecessaryDataForControl = () => {
  const nodes = farmlandsStore.nodes || []
  const groups = farmlandsStore.groups || []
  return nodes.length > 0 && groups.length > 0 && localZones.value.length > 0
}

/**
 * Limpia todos los datos del componente
 * Resetea estados, caché y requests pendientes
 */
function clearData() {
  // Limpiar arrays de datos
  weeklyIrrigation.value = []
  weeklyIrrigationByZone.value = []
  weeklyData.value = []
  weeklyBarMaxValue.value = 0
  irrigationData.value = []
  localZones.value = []

  // Limpiar opciones de gráficos
  eficienciaGaugeOptions.value = null
  eficienciaRecommendedGaugeOptions.value = null
  eficienciaAyerHydroponicGaugeOptions.value = null
  eficienciaHoyHydroponicGaugeOptions.value = null
  hoyEfficiencyMessage.value = null

  // Resetear flags de sensores
  sensorsDataRequested.value = false
  sensorsData.value = null
  sensorsDataPromise.value = null
  sensorsDataLastRequestKey.value = null
  
  // Limpiar estados de zonas
  zoneIrrigationStatus.value = {}
  noIrrigationNodesAssociated.value = false
  irrigationColorsCalculated.value = false
  zoneYesterdayVolumes.value = {}

  // Resetear managers
  loadingManager.reset()
  dateUtils.clearCache()
  irrigationManager.clearCache()
  
  // Limpiar el orchestrator (caché y requests pendientes)
  dataOrchestrator.reset()
  
}

async function loadFarmlandData() {
  if (loadingManager.isLoading('data')) {
    return
  }

  loadingManager.setLoading('data', true)
  try {
    if (!showControl.value) {
      await loadEficienciaSectionData()
    } else {
      initializeLocalZones()
    }
  } catch (error) {
  } finally {
    loadingManager.setLoading('data', false)
    if (!showControl.value) {
      loadingManager.setLoading('weeklyBar', false)
    }
  }
}

async function loadEficienciaSectionData() {
  loadingManager.setLoading('weeklyBar', true)
  await fetchWeeklyData()
  updatePolygonColorsByIrrigation()
}

function initializeLocalZones() {
  const storeZones = farmlandsStore.zones
  localZones.value = storeZones.map(zone => {
    const existingZone = localZones.value.find(z => z.id === zone.id)
    
    const newZone = Object.assign({}, zone, {
      polygonColor: existingZone ? existingZone.polygonColor : COLORS.NO_DATA,
      polygonStrokeColor: existingZone ? existingZone.polygonStrokeColor : COLORS.NO_DATA
    })
    
    return newZone
  })
  
}

async function fetchWeeklyData() {
  loadingManager.setLoading('weeklyBar', true)
  try {
    const storeZones = farmlandsStore.zones
    initializeZonesIfEmpty(storeZones)

    if (localZones.value.length > 0) {
      const allZoneData = await fetchAllZonesData()
      processWeeklyDataResults(allZoneData)
    }
  } catch (e) {
    resetWeeklyData()
  } finally {
    loadingManager.setLoading('weeklyBar', false)
  }
}

function initializeZonesIfEmpty(storeZones) {
  if (localZones.value.length === 0) {
    localZones.value = storeZones.map(zone => Object.assign({}, zone, {
      polygonColor: COLORS.NO_DATA,
      polygonStrokeColor: COLORS.NO_DATA
    }))
  } else {
    updateExistingZones(storeZones)
  }
}

function updateExistingZones(storeZones) {
  localZones.value = storeZones.map(zone => {
    const existingZone = localZones.value.find(z => z.id === zone.id)
    return Object.assign({}, zone, {
      polygonColor: existingZone ? existingZone.polygonColor : COLORS.NO_DATA,
      polygonStrokeColor: existingZone ? existingZone.polygonStrokeColor : COLORS.NO_DATA
    })
  })
}

async function fetchAllZonesData() {
  const todayMidnight = dateUtils.getTodayMidnight()
  const zonePromises = localZones.value.map(async (zone) => {
    try {
      const response = await DataService.requestZoneWeeklyIndicators(farmland.value.code, zone.id)
      const zoneData = response?.data || []
      zone.indicator = findTodayDataInWeekly(zoneData, todayMidnight)
      return {
        zoneId: zone.id,
        zoneIdMapa: zone.idMapa || zone.id,
        zoneData: zoneData
      }
    } catch (e) {
      zone.indicator = null
      return {
        zoneId: zone.id,
        zoneIdMapa: zone.idMapa || zone.id,
        zoneData: []
      }
    }
  })

  // Execute requests in parallel but keep per-zone error isolation
  const allZoneData = await Promise.all(zonePromises)
  return allZoneData
}

function processWeeklyDataResults(allZoneData) {
  weeklyData.value = allZoneData.length > 0 ? allZoneData[0].zoneData : []

  const weekDates = dateUtils.getWeekDates()
  weeklyIrrigationByZone.value = processIrrigationDataUnified(allZoneData, weekDates)
  weeklyIrrigation.value = weeklyIrrigationByZone.value.length > 0 ? weeklyIrrigationByZone.value[0].zoneData : []
  processEficienciaData(weekDates)
}

function resetWeeklyData() {
  weeklyData.value = []
  weeklyIrrigationByZone.value = []
  weeklyBarMaxValue.value = 0
}

function findTodayDataInWeekly(weeklyData, todayMidnight) {
  return weeklyData.find(d => {
    const dDate = d.created_on || d.date
    if (!dDate) return false
    const dObj = new Date(dDate)
    const dMidnight = new Date(dObj.getFullYear(), dObj.getMonth(), dObj.getDate(), 0, 0, 0)
    return dMidnight.getTime() === todayMidnight.getTime()
  }) || null
}

function processIrrigationDataUnified(allZoneData, weekDates) {
  return allZoneData.map(zoneInfo => {
    const { results, totalWeekVolume } = irrigationManager.processZoneIrrigationData(
      zoneInfo.zoneData,
      weekDates
    )

    return {
      zoneId: zoneInfo.zoneId,
      zoneIdMapa: zoneInfo.zoneIdMapa,
      zoneData: results,
      totalWeekVolume: totalWeekVolume
    }
  })
}

function processEficienciaData(weekDates) {
  irrigationData.value = []

  weekDates.forEach(date => {
    const dayData = irrigationManager.findDayData(weeklyData.value, date)
    if (dayData) irrigationData.value.push(dayData)
  })
}

/**
 * Muestra la sección de eficiencia
 * Carga datos semanales si es necesario y genera gráficos
 */
const showEficienciaSection = async () => {
  
  showControl.value = false
  loadingManager.setLoading('control', false)
  noIrrigationNodesAssociated.value = false

  applyStaticPadding()

  if (irrigationData.value.length > 0) {
    await generateEficienciaCharts()
  } else if (weeklyData.value.length > 0) {
    const weekDates = dateUtils.getWeekDates()
    processEficienciaData(weekDates)
    await generateEficienciaCharts()
  } else {
    loadingManager.setLoading('weeklyBar', true)
    try {
      await fetchWeeklyData()
      await generateEficienciaCharts()
    } catch (error) {
    } finally {
      loadingManager.setLoading('weeklyBar', false)
    }
  }
}

/**
 * Muestra la sección de control
 * Limpia datos de eficiencia y carga datos de sensores
 */
const showControlSection = async () => {
  
  // 1. Cambiar a modo control
  showControl.value = true
  
  // 2. Limpiar datos de eficiencia
  eficienciaGaugeOptions.value = null
  eficienciaRecommendedGaugeOptions.value = null
  eficienciaAyerHydroponicGaugeOptions.value = null
  eficienciaHoyHydroponicGaugeOptions.value = null
  hoyEfficiencyMessage.value = null
  
  // 3. Resetear estados de control
  noIrrigationNodesAssociated.value = false
  weeklyIrrigationByZone.value = []
  weeklyBarMaxValue.value = 0
  irrigationColorsCalculated.value = false
  
  // 4. Resetear flags de carga para permitir nueva request
  sensorsDataRequested.value = false
  sensorsDataPromise.value = null
  
  // 5. Ajustar padding del mapa
  adjustPaddingBasedOnZones(zones.value)

  try {
    // 6. Inicializar zonas si no existen
    if (localZones.value.length === 0) {
      initializeLocalZones()
    }
    
    // 7. Cargar datos de sensores (el orchestrator maneja loading states)
    await requestSensorsData()
  } catch (error) {
    loadingManager.setLoading('control', false)
    loadingManager.setLoading('weeklyBar', false)
  }
}

/**
 * Request sensors data con arquitectura mejorada
 * Ahora usa el DataLoadingOrchestrator para:
 * - Gestión de caché con TTL
 * - Deduplicación de requests
 * - Retry automático con backoff
 * - Timeout configurable
 * - Cancelación de requests
 */
const requestSensorsData = async () => {

  try {
    // 1. Obtener nodos y grupos
    const { nodes, groups } = getNodesAndGroups()
    const { irrigationNodes, associatedNodes } = filterIrrigationNodes(nodes, groups)

    // 2. Validar que hay nodos de riego asociados
    if (associatedNodes.length === 0) {
      handleNoIrrigationNodes()
      return null
    }

    // 3. Construir request body
    const requestBody = buildSensorRequest(associatedNodes)

    // 4. Marcar como solicitado
    sensorsDataRequested.value = true

    // 5. Usar el orchestrator para cargar datos (con caché, retry, timeout)
    const fetcher = async (params, signal) => {
      const response = await DataService.requestSensorData(
        farmland.value.code, 
        params, 
        { signal }
      )
      return normalizeSensorResponse(response)
    }

    // El orchestrator maneja: caché, deduplicación, retry, timeout y loading states
    const result = await dataOrchestrator.loadSensorsData(
      requestBody,
      fetcher,
      { 
        forceRefresh: false,
        cacheTTL: 5 * 60 * 1000 // 5 minutos
      }
    )

    // 6. Guardar resultado
    sensorsData.value = result

    // 7. Validar datos
    if (!result || !result.measures || result.measures.length === 0) {
      handleEmptySensorData()
      return result
    }

    // 8. Procesar datos si estamos en modo control
    if (showControl.value) {
      processSensorsDataForControl()
    }

    return result
  } catch (error) {
    sensorsDataRequested.value = false
    handleEmptySensorData()
    return null
  }
}

const getNodesAndGroups = () => {
  const nodes = farmlandsStore.nodes || []
  const groups = farmlandsStore.groups || []
  return { nodes, groups }
}

const filterIrrigationNodes = (nodes, groups) => {
  const irrigationNodes = nodes.filter(node =>
    node.sensors && node.sensors.some(sensor =>
      isIrrigationSensor(sensor.sensor_type)
    )
  )

  if (irrigationNodes.length === 0) {
    return { irrigationNodes: [], associatedNodes: [] }
  }

  const zoneNodeIds = new Set()
  groups.forEach(group => {
    if (group.zone && group.nodes && group.nodes.length > 0) {
      group.nodes.forEach(nodeId => zoneNodeIds.add(nodeId))
    }
  })

  const associatedNodes = irrigationNodes.filter(node => zoneNodeIds.has(node.id))

  return { irrigationNodes, associatedNodes }
}

const buildSensorRequest = (associatedNodes) => {
  const today = new Date()
  const fromTimestamp = Math.floor((today.getTime() - (8 * 24 * 60 * 60 * 1000)) / 1000)
  const toTimestamp = Math.floor(today.getTime() / 1000)

  return {
    nodes: associatedNodes.map(node => ({
      id: node.code,
      sensors: node.sensors
        .filter(sensor => isIrrigationSensor(sensor.sensor_type))
        .map(sensor => sensor.id),
      from_date: fromTimestamp,
      to_date: toTimestamp
    }))
  }
}

const buildZoneToNodesMapping = (groups) => {
  const zoneToNodes = {}

  groups.forEach(group => {
    if (group.zone && group.nodes && group.nodes.length > 0) {
      const zoneId = group.zone.id || group.zone
      if (!zoneToNodes[zoneId]) {
        zoneToNodes[zoneId] = []
      }
      zoneToNodes[zoneId].push(...group.nodes)
    }
  })

  return zoneToNodes
}

const processSensorsDataForControl = () => {
  
  if (!sensorsData.value || !sensorsData.value.measures || sensorsData.value.measures.length === 0) {
    handleEmptySensorData()
    return
  }

  const groups = farmlandsStore.groups || []
  const zoneToNodes = buildZoneToNodesMapping(groups)
  

  processZonesIrrigationStatus(zoneToNodes)
  generateWeeklyBarsFromSensors(zoneToNodes)
  calculateZoneYesterdayVolumes(zoneToNodes)
  // If generateWeeklyBarsFromSensors didn't produce data (mapping mismatch), try fallback
  if (!weeklyIrrigationByZone.value || weeklyIrrigationByZone.value.length === 0) {
    fallbackPopulateWeeklyFromMeasures(sensorsData.value?.measures || [])
  }

  updatePolygonColorsByIrrigation()

  // Actualizar el mapa con los nuevos colores
  if (mapRef.value) {
    mapRef.value.updateZones()
  }

  loadingManager.setLoading('control', false)
  loadingManager.setLoading('weeklyBar', false)
  
}

// Fallback: try to build weeklyIrrigationByZone from measures when zone->node mapping fails
function fallbackPopulateWeeklyFromMeasures(measures) {
  try {
    const weekDates = dateUtils.getWeekDates()
    const zonesResult = localZones.value.map(zone => {
      const zoneName = (zone.name || '') .trim().toLowerCase()
      // find measure that matches irrigation types
      let matchedMeasure = null
      for (const m of measures) {
        if (m.code && isIrrigationMeasure(m.code) && Array.isArray(m.series)) {
          const found = m.series.find(s => (s.name || '').toLowerCase().includes(zoneName) || (zoneName && s.name && s.name.toLowerCase().includes(zoneName.split(' ')[0])))
          if (found) {
            matchedMeasure = found
            break
          }
        }
      }

      const zoneData = weekDates.map(date => {
        const dateKey = dateUtils.formatDateKey(date)
        let value = 0
        let hasData = false

        if (matchedMeasure && Array.isArray(matchedMeasure.data)) {
          const point = matchedMeasure.data.find(p => {
            const t = Array.isArray(p.value) ? p.value[0] : (p.name || p.value?.[0])
            if (!t) return false
            const d = new Date(t * 1000)
            return dateUtils.formatDateKey(d) === dateKey
          })
          if (point) {
            value = Array.isArray(point.value) ? (point.value[1] || 0) : (point.value?.[1] || 0)
            hasData = true
          }
        }

        const color = hasData ? (value > CONFIG.IRRIGATION_THRESHOLD ? COLORS.IRRIGATED : COLORS.NOT_IRRIGATED) : COLORS.NO_DATA
        const normalizedHeight = hasData ? Math.max(12, Math.min(120, Math.round((value / Math.max(1, value)) * 108) + 12)) : 12

        return {
          label: date.toLocaleDateString('es-ES', { weekday: 'short' }),
          color,
          value,
          actualVolume: hasData ? value.toFixed(2) : 0,
          hasData,
          normalizedHeight
        }
      })

      return {
        zoneId: zone.id,
        zoneIdMapa: zone.idMapa || zone.id,
        zoneData
      }
    })

    weeklyIrrigationByZone.value = zonesResult
  } catch (e) {
    weeklyIrrigationByZone.value = []
  }
}

const handleEmptySensorData = () => {
  // Set default colors for zones when no sensor data is available
  localZones.value.forEach(zone => {
    zone.polygonColor = COLORS.NO_DATA
    zone.polygonStrokeColor = COLORS.NO_DATA
  })
  
  // Create empty weekly data
  weeklyIrrigationByZone.value = localZones.value.map(zone => ({
    zoneId: zone.id,
    zoneIdMapa: zone.idMapa || zone.id,
    zoneData: dateUtils.getWeekDates().map(date => ({
      label: date.toLocaleDateString('es-ES', { weekday: 'short' }),
      color: COLORS.NO_DATA,
      value: 0,
      actualVolume: 0,
      hasData: false
    }))
  }))
  
  loadingManager.setLoading('control', false)
  loadingManager.setLoading('weeklyBar', false)
}

const processZonesIrrigationStatus = (zoneToNodes) => {
  localZones.value.forEach(zone => {
    const nodesForZone = zoneToNodes[zone.id]
    const zoneStatus = calculateZoneIrrigationStatus(zone.id, nodesForZone)
    zoneIrrigationStatus.value[zone.id] = zoneStatus

    const yesterday = dateUtils.getYesterdayKey()
    const yesterdayStatus = zoneStatus[yesterday]

    const color = irrigationManager.getColorForStatus(yesterdayStatus)
    zone.polygonColor = color
    zone.polygonStrokeColor = color
  })

  // irrigationColorsCalculated.value = true // Movido a updatePolygonColorsByIrrigation

}

const calculateZoneIrrigationStatus = (zoneId, nodeIds) => {
  if (!nodeIds || nodeIds.length === 0) {
    return createEmptyWeekStatus()
  }

  const weekStatus = {}
  const weekDates = dateUtils.getWeekDates()
  
  weekDates.forEach(date => {
    const dayKey = dateUtils.formatDateKey(date)
    const dayStatus = sensorManager.calculateDayIrrigationStatus(
      sensorsData.value,
      nodeIds,
      date
    )
    weekStatus[dayKey] = dayStatus
  })

  const yesterdayKey = dateUtils.getYesterdayKey()
  if (!weekStatus[yesterdayKey]) {
    const yesterday = new Date()
    yesterday.setDate(yesterday.getDate() - 1)
    const yesterdayStatus = sensorManager.calculateDayIrrigationStatus(
      sensorsData.value,
      nodeIds,
      yesterday
    )
    weekStatus[yesterdayKey] = yesterdayStatus
  }

  return weekStatus
}

const createEmptyWeekStatus = () => {
  const weekStatus = {}
  const weekDates = dateUtils.getWeekDates()

  weekDates.forEach(date => {
    weekStatus[dateUtils.formatDateKey(date)] = {
      irrigated: null,
      color: COLORS.NO_DATA
    }
  })

  const yesterdayKey = dateUtils.getYesterdayKey()
  if (!weekStatus[yesterdayKey]) {
    weekStatus[yesterdayKey] = { irrigated: null, color: COLORS.NO_DATA }
  }

  return weekStatus
}

const generateWeeklyBarsFromSensors = (zoneToNodes) => {
  const nodes = farmlandsStore.nodes || []
  const weekDates = dateUtils.getWeekDates()
  
  
  const nodeIdToName = {}
  nodes.forEach(node => {
    nodeIdToName[node.id] = (node.name || '').trim().toLowerCase()
  })

  // MEJORA: Consolidar todas las series de riego en una estructura única
  // El backend puede enviar múltiples measures con el mismo code pero diferentes series
  const allIrrigationSeries = []
  
  if (sensorsData.value && sensorsData.value.measures) {
    sensorsData.value.measures.forEach(measure => {
      if (isIrrigationMeasure(measure.code) && measure.series) {
        measure.series.forEach(series => {
          if (series.name && series.data) {
            allIrrigationSeries.push({
              name: series.name.trim(),
              data: series.data
            })
          }
        })
      }
    })
  }
  
  allIrrigationSeries.forEach(series => {
  })

  // Calcular el valor máximo global para normalización
  let globalMaxValue = 0
  
  // Primera pasada: calcular máximo de TODAS las series
  allIrrigationSeries.forEach(series => {
    series.data.forEach(point => {
      const volume = point.value[1] || 0
      if (volume > globalMaxValue) {
        globalMaxValue = volume
      }
    })
  })
  
  // Establecer el máximo global (mínimo 1 para evitar división por cero)
  weeklyBarMaxValue.value = Math.max(globalMaxValue, 1)

  weeklyIrrigationByZone.value = localZones.value.map(zone => {
    const nodeIds = zoneToNodes[zone.id]

    if (!nodeIds || nodeIds.length === 0) {
      const results = weekDates.map(date => ({
        label: date.toLocaleDateString('es-ES', { weekday: 'short' }),
        color: COLORS.NO_DATA,
        value: 0,
        actualVolume: 0,
        hasData: false,
        normalizedHeight: 12,
        date: date
      }))
      return {
        zoneId: zone.id,
        zoneIdMapa: zone.idMapa || zone.id,
        zoneData: results
      }
    }

    // MEJORA: Matching más robusto con múltiples estrategias
    const zoneIdentifiers = [
      zone.name?.trim().toLowerCase(),
      zone.idMapa?.toString().trim().toLowerCase(),
      `llave ${zone.idMapa}`.toLowerCase(),
      `llave${zone.idMapa}`.toLowerCase(),
      zone.id?.toString()
    ].filter(Boolean)
    

    const volumesByDate = new Map()
    
    // MEJORA: Usar la lista consolidada de series
    allIrrigationSeries.forEach(series => {
      const seriesName = series.name.trim().toLowerCase()
      
      // Intentar múltiples estrategias de matching
      const matchesZone = zoneIdentifiers.some(identifier => {
        // Estrategia 1: Coincidencia exacta de substring
        if (seriesName.includes(identifier) || identifier.includes(seriesName)) {
          return true
        }
        
        // Estrategia 2: Extrae números y compara
        const seriesNumbers = seriesName.match(/\d+/g)
        const identifierNumbers = identifier.match(/\d+/g)
        
        if (seriesNumbers && identifierNumbers) {
          return seriesNumbers.some(num => identifierNumbers.includes(num))
        }
        
        return false
      })

      if (!matchesZone) {
        return
      }

      series.data.forEach(point => {
        const timestamp = point.value[0]
        const volume = point.value[1] || 0
        const date = new Date(timestamp * 1000)
        const dateKey = dateUtils.formatDateKey(date)

        if (!volumesByDate.has(dateKey)) {
          volumesByDate.set(dateKey, { total: 0, count: 0 })
        }

        const dateData = volumesByDate.get(dateKey)
        dateData.total += volume
        dateData.count += 1
      })
    })

    const results = weekDates.map(date => {
      const dateKey = dateUtils.formatDateKey(date)
      const dateData = volumesByDate.get(dateKey)
      
      let volume = 0
      let hasData = false
      
      if (dateData && dateData.count > 0) {
        volume = dateData.total / dateData.count
        hasData = true
      }

      const color = hasData 
        ? (volume > CONFIG.IRRIGATION_THRESHOLD ? COLORS.IRRIGATED : COLORS.NOT_IRRIGATED)
        : COLORS.NO_DATA

      // Calcular altura normalizada
      const normalizedHeight = hasData 
        ? Math.max(12, Math.min(120, Math.round((volume / weeklyBarMaxValue.value) * 108) + 12))
        : 12

      return {
        label: date.toLocaleDateString('es-ES', { weekday: 'short' }),
        color: color,
        value: volume,
        actualVolume: volume.toFixed(2),
        hasData: hasData,
        normalizedHeight: normalizedHeight,
        date: date  // IMPORTANTE: Incluir fecha para búsqueda posterior
      }
    })

    return {
      zoneId: zone.id,
      zoneIdMapa: zone.idMapa || zone.id,
      zoneData: results
    }
  })

  weeklyIrrigation.value = weeklyIrrigationByZone.value.length > 0 
    ? weeklyIrrigationByZone.value[0].zoneData 
    : []
    
}

/**
 * Calcula los volúmenes de ayer para cada zona
 * Usa en los tags/iconos del mapa
 */
const calculateZoneYesterdayVolumes = (zoneToNodes) => {
  
  if (!localZones.value || !sensorsData.value) {
    return
  }

  const yesterday = new Date()
  yesterday.setDate(yesterday.getDate() - 1)
  const yesterdayKey = dateUtils.formatDateKey(yesterday)
  

  // MEJORA: Consolidar series como en generateWeeklyBarsFromSensors
  const allIrrigationSeries = []
  
  if (sensorsData.value.measures) {
    sensorsData.value.measures.forEach(measure => {
      if (isIrrigationMeasure(measure.code) && measure.series) {
        measure.series.forEach(series => {
          if (series.name && series.data) {
            allIrrigationSeries.push({
              name: series.name.trim(),
              data: series.data
            })
          }
        })
      }
    })
  }

  localZones.value.forEach(zone => {
    const nodeIds = zoneToNodes[zone.id]
    
    if (!nodeIds || nodeIds.length === 0) {
      zoneYesterdayVolumes.value[zone.id] = 0
      return
    }

    // MEJORA: Mismo matching robusto que generateWeeklyBarsFromSensors
    const zoneIdentifiers = [
      zone.name?.trim().toLowerCase(),
      zone.idMapa?.toString().trim().toLowerCase(),
      `llave ${zone.idMapa}`.toLowerCase(),
      `llave${zone.idMapa}`.toLowerCase(),
      zone.id?.toString()
    ].filter(Boolean)

    let totalVolume = 0
    let count = 0

    allIrrigationSeries.forEach(series => {
      const seriesName = series.name.trim().toLowerCase()
      
      const matchesZone = zoneIdentifiers.some(identifier => {
        if (seriesName.includes(identifier) || identifier.includes(seriesName)) {
          return true
        }
        
        const seriesNumbers = seriesName.match(/\d+/g)
        const identifierNumbers = identifier.match(/\d+/g)
        
        if (seriesNumbers && identifierNumbers) {
          return seriesNumbers.some(num => identifierNumbers.includes(num))
        }
        
        return false
      })

      if (!matchesZone) return

      series.data.forEach(point => {
        const timestamp = point.value[0]
        const date = new Date(timestamp * 1000)
        const dateKey = dateUtils.formatDateKey(date)

        if (dateKey === yesterdayKey) {
          totalVolume += (point.value[1] || 0)
          count++
        }
      })
    })

    const averageVolume = count > 0 ? totalVolume / count : 0
    zoneYesterdayVolumes.value[zone.id] = averageVolume
    
  })
  
}

function adjustPaddingBasedOnZones(zones) {
  if (mapRef.value && zones && zones.length > 0) {
    const padding = calculatePaddingByZoneCount(zones.length)
  }
}

function applyStaticPadding() {
  if (mapRef.value) {
  }
}

function shouldCenterMap(newZones, oldZones) {
  if (!oldZones || oldZones.length === 0) return true
  if (!newZones || newZones.length === 0) return false
  
  return hasSignificantChange(newZones, oldZones)
}

function hasSignificantChange(newZones, oldZones) {
  if (!newZones || !oldZones) return true
  if (newZones.length !== oldZones.length) return true
  
  return newZones.some((newZone, index) => {
    const oldZone = oldZones[index]
    if (!oldZone) return true
    
    const latDiff = Math.abs(newZone.latitude1 - oldZone.latitude1)
    const lngDiff = Math.abs(newZone.longitude1 - oldZone.longitude1)
    
    return latDiff > 0.001 || lngDiff > 0.001
  })
}

function debouncedFitBounds(useAnimation, delay, forceUpdate) {
  clearTimeout(fitBoundsTimeout.value)
  
  fitBoundsTimeout.value = setTimeout(() => {
    if (mapRef.value && zones.value && zones.value.length > 0) {
      fitBounds(0, useAnimation, forceUpdate) // ESTA LÍNEA ES CRUCIAL
    }
  }, delay || 100)
}

const fitBounds = (retry = 0, animate = true, force = false) => {
  const now = Date.now()
  const timeSinceLastCall = now - lastFitBoundsCall.value
  if (isMapCentering.value && timeSinceLastCall < 500 && !force && retry === 0) {
    return
  }
    lastFitBoundsCall.value = now

  if (!window.google?.maps)
  
   return
}

const getMapObject = () => {
  if (mapRef.value?.getMap) {
    return mapRef.value.getMap()
  }
  return mapRef.value?.map
}

const shouldImproveCenter = (newBounds) => {
  const map = getMapObject()
  if (!map || !window.google?.maps) return false
  
  try {
    const currentBounds = map.getBounds()
    if (!currentBounds) return true
    
    const newCenter = newBounds.getCenter()
    const currentCenter = currentBounds.getCenter()
    
    let distance = 0
    if (window.google.maps.geometry?.spherical) {
      distance = window.google.maps.geometry.spherical.computeDistanceBetween(currentCenter, newCenter)
    } else {
      const latDiff = Math.abs(currentCenter.lat() - newCenter.lat())
      const lngDiff = Math.abs(currentCenter.lng() - newCenter.lng())
      distance = Math.sqrt(latDiff * latDiff + lngDiff * lngDiff) * 111000
    }
    
    return distance > 200
    
  } catch (error) {
    return true
  }
}

const addZonesToBounds = (bounds, zones) => {
  if (!window.google?.maps) return
  
  zones.forEach((zone) => {
    if (zone.latitude1 && zone.longitude1 && 
        zone.latitude2 && zone.longitude2 && 
        zone.latitude3 && zone.longitude3 && 
        zone.latitude4 && zone.longitude4) {
      
      try {
        const latlngs = [
          new window.google.maps.LatLng(zone.latitude1, zone.longitude1),
          new window.google.maps.LatLng(zone.latitude2, zone.longitude2),
          new window.google.maps.LatLng(zone.latitude3, zone.longitude3),
          new window.google.maps.LatLng(zone.latitude4, zone.longitude4)
        ]
        
        latlngs.forEach((position) => {
          if (position && !isNaN(position.lat()) && !isNaN(position.lng())) {
            bounds.extend(position)
          }
        })
        
        const center = getZoneCenter(zone)
        if (center && !isNaN(center.lat) && !isNaN(center.lng)) {
          const offset = 0.001
          bounds.extend(new window.google.maps.LatLng(center.lat + offset, center.lng + offset))
          bounds.extend(new window.google.maps.LatLng(center.lat - offset, center.lng - offset))
        }
      } catch (error) {
      }
    }
  })
}

const calculateMapPadding = (zones) => {
  const isMobile = window.innerWidth < 768
  const zoneCount = zones ? zones.length : 0
  
  if (isMobile) {
    const bottomSection = document.querySelector('.bottom-section')
    const bottomSectionHeight = bottomSection ? bottomSection.offsetHeight : 300
    
    if (zoneCount > 10) {
      return { 
        top: 30,
        right: 8, 
        bottom: Math.max(bottomSectionHeight - 200, 100),
        left: 8 
      }
    } else {
      return { 
        top: 40, 
        right: 15, 
        bottom: Math.max(bottomSectionHeight - 200, 100),
        left: 15 
      }
    }
  } else {
    let topPadding = 40
    let rightPadding = 60
    let bottomPadding = 300
    let leftPadding = 60
    
    if (zoneCount === 1) {
      topPadding = 60
      rightPadding = 80
      bottomPadding = 250
      leftPadding = 80
    } else if (zoneCount === 2) {
      topPadding = 120
      rightPadding = 70
      bottomPadding = 350
      leftPadding = 70
    } else if (zoneCount <= 3) {
      topPadding = 80
      rightPadding = 70
      bottomPadding = 280
      leftPadding = 70
    } else if (zoneCount > 10) {
      topPadding = 30
      rightPadding = 50
      bottomPadding = 350
      leftPadding = 50
    }
    
    return { 
      top: topPadding, 
      right: rightPadding, 
      bottom: bottomPadding, 
      left: leftPadding 
    }
  }
}

const animatedFitBounds = (map, bounds, padding, zoneCount) => {
  isMapCentering.value = true
  
  const center = bounds.getCenter()
  const currentCenter = map.getCenter()
  
  let distance = 0
  try {
    if (window.google.maps.geometry?.spherical) {
      distance = window.google.maps.geometry.spherical.computeDistanceBetween(currentCenter, center)
    } else {
      const latDiff = Math.abs(currentCenter.lat() - center.lat())
      const lngDiff = Math.abs(currentCenter.lng() - center.lng())
      distance = Math.sqrt(latDiff * latDiff + lngDiff * lngDiff) * 111000
    }
  } catch (error) {
    distance = 0
  }

  const isCloseOrSingleZone = distance < 2000 || zoneCount === 1
  
  if (isCloseOrSingleZone) {
    gentleFitBounds(map, bounds, padding, zoneCount)
  } else {
    smoothTransitionToLocation(map, center, bounds, padding, zoneCount)
  }
}

const gentleFitBounds = (map, bounds, padding, zoneCount) => {
  const center = bounds.getCenter()
  
  
  map.panTo(center)
  
  setTimeout(() => {
    map.fitBounds(bounds, padding)
    
    nextTick(() => {
      setTimeout(() => {
        adjustZoomIfNeeded(map, zoneCount)
        isMapCentering.value = false
      }, 150)
    })
  }, 250)
}

const smoothTransitionToLocation = (map, targetCenter, bounds, padding, zoneCount) => {
  isMapCentering.value = true
  
  map.panTo(targetCenter)
  
  setTimeout(() => {
    map.fitBounds(bounds, padding)
    
    nextTick(() => {
      setTimeout(() => {
        adjustZoomIfNeeded(map, zoneCount)
        isMapCentering.value = false
      }, 200)
    })
  }, 500)
}

const adjustZoomIfNeeded = (map, zoneCount) => {
  const currentZoom = map.getZoom()
  const isMobile = window.innerWidth < 768
  let targetZoom = currentZoom

  if (isMobile) {
    if (zoneCount === 1) {
      targetZoom = Math.min(currentZoom + 0.8, 18)
    } else if (zoneCount === 2) {
      targetZoom = Math.min(currentZoom + 0.2, 16)
    } else if (zoneCount <= 3) {
      targetZoom = Math.min(currentZoom + 0.6, 17)
    } else if (zoneCount > 10) {
      targetZoom = Math.min(currentZoom + 1.4, 17)
    } else {
      targetZoom = Math.min(currentZoom + 0.5, 16)
    }
  } else {
    if (zoneCount === 1) {
      targetZoom = Math.min(currentZoom + 1, 20)
    } else if (zoneCount === 2) {
      targetZoom = Math.min(currentZoom + 1.0, 19)
    } else if (zoneCount <= 3) {
      targetZoom = Math.min(currentZoom + 0.5, 18)
    } else if (zoneCount > 10) {
      targetZoom = Math.max(currentZoom - 0.5, 10)
    }
  }

  // Force minimum zoom for single zone to ensure visibility
  if (zoneCount === 1) {
    targetZoom = Math.max(targetZoom, 15)  // Reducido de 18 a 15
  }

  if (Math.abs(targetZoom - currentZoom) > 0.1) {
    map.setZoom(Math.round(targetZoom))
  }
}

function initializeMap() {
  
  if (!mapRef.value) {
    return
  }

  let attempts = 0
  const maxAttempts = 100
  
  const checkMap = setInterval(() => {
    attempts++
    const map = mapRef.value?.map
    
    if (map && window.google?.maps) {
      clearInterval(checkMap)
      
      
      // Inicializar zoom
      currentZoom.value = map.getZoom()
      
      // Listener de cambio de zoom
      window.google.maps.event.addListener(map, 'zoom_changed', () => {
        currentZoom.value = map.getZoom()
      })
      
      // Listener de tiles cargados (primera vez)
      window.google.maps.event.addListenerOnce(map, 'tilesloaded', () => {
        nextTick(() => {
          if (!isInitialLoad.value) {
            fitBounds(0, false)
          }
        })
      })
      
      // Fit bounds inicial con delay
      setTimeout(() => {
        if (zones.value && zones.value.length > 0) {
          fitBounds(0, true)
        }
      }, 500) // Dar tiempo a que se carguen las zonas
      
    } else if (attempts >= maxAttempts) {
      clearInterval(checkMap)
    } else if (attempts % 10 === 0) {
    }
  }, 100)
}

const onMapReady = () => {
  const map = getMapObject()
  if (map) {
    // Listener para cambios de zoom
    window.google.maps.event.addListener(map, 'zoom_changed', () => {
      currentZoom.value = map.getZoom()
    })

    // Forzar centrado manual si hay zonas
    if (zones.value && zones.value.length > 0) {
      setTimeout(() => {
        const zone = zones.value[0]
        const center = getZoneCenter(zone)
        map.setCenter(new window.google.maps.LatLng(center.lat, center.lng))
        const targetZoom = getFixedZoom()
        map.setZoom(targetZoom)
        currentZoom.value = targetZoom
      }, 1000)
    }
  }
}

function redirectToFirstZone() {
  const storeZones = farmlandsStore.zones
  if (storeZones && storeZones.length > 0) {
    router.push({
      name: 'indicators',
      params: {
        farmland: farmland.value.code,
        zone: storeZones[0].id
      }
    })
  }
}

function calculateIrrigationTotals() {
  return irrigationData.value.reduce((acc, entry) => {
    if (entry) {
      acc.ETc_RIA_daily += +(entry.ETc_RIA_daily || 0)
      acc.irrigation_applied_recommended_daily += +(entry.irrigation_applied_recommended_daily || 0)
      acc.irrigation_applied += +(entry.irrigation_applied || 0)
    }
    return acc
  }, { ETc_RIA_daily: 0, irrigation_applied_recommended_daily: 0, irrigation_applied: 0 })
}

function calculateEfficiencies(totals, defaults) {
  const ratio = (num, den) =>
    den > 0 ? Math.min(100, Math.round((num / den) * 100)) : defaults.efficiency

  return {
    irrigation_efficiency: ratio(totals.ETc_RIA_daily, totals.irrigation_applied),
    irrigation_agroair:   ratio(totals.ETc_RIA_daily, totals.irrigation_applied_recommended_daily)
  }
}

// Normaliza la respuesta del backend de hidroponía
function normalizeHydroData(data) {
  return {
    last7:     data?.efficiency_last_7_days?.value ?? null,
    yesterday: data?.efficiency_yesterday?.value   ?? null,
    today:     (data?.efficiency_today?.value ?? null)
  }
}

const refreshMapBounds = () => {
  if (zones.value && zones.value.length > 0) {
    nextTick(() => {
      fitBounds(0, false)
    })
  }
}

const calculatePaddingByZoneCount = (zoneCount) => {
  const basePadding = 40
  const paddingPerZone = 10
  return basePadding + (zoneCount * paddingPerZone)
}

function initialize() {
  showControl.value = true
  isInitialLoad.value = true
  isMapCentering.value = false
  //currentZoom.value = 10
  currentZoom.value = getFixedZoom()
  sensorsDataRequested.value = false
  irrigationColorsCalculated.value = false
  
  if (farmland.value.premium) {
    initializeMap()
  } else {
    redirectToFirstZone()
  }
}

const handleNoIrrigationNodes = () => {
  noIrrigationNodesAssociated.value = true
  loadingManager.setLoading('control', false)
  loadingManager.setLoading('weeklyBar', false)
}

const retryDataLoad = () => {
  if (hasNecessaryDataForControl()) {
    sensorsDataRequested.value = false
    requestSensorsData()
  }
}

function updatePolygonColorsByIrrigation() {
  
  if (localZones.value && localZones.value.length > 0) {
    // Crear un nuevo array con las zonas actualizadas para forzar la reactividad de Vue 3
    localZones.value = localZones.value.map(zone => {
      let color = COLORS.NO_DATA
      const zoneBarData = weeklyIrrigationByZone.value.find(z => z.zoneId === zone.id)
      
      if (zoneBarData && Array.isArray(zoneBarData.zoneData) && zoneBarData.zoneData.length > 0) {
        const lastBar = zoneBarData.zoneData[zoneBarData.zoneData.length - 1]
        if (lastBar && lastBar.color) {
          color = lastBar.color
        } else {
        }
      } else {
      }
      
      // Retornar un nuevo objeto con las propiedades actualizadas
      return {
        ...zone,
        polygonColor: color,
        polygonStrokeColor: color
      }
    })
  }

  
  // Forzar actualización del mapa
  if (mapRef.value && mapRef.value.updateZones) {
    mapRef.value.updateZones()
  } else {
  }
  // Indicar que los colores ya fueron calculados para permitir renderizar las zonas
  irrigationColorsCalculated.value = true
}

  const generateEficienciaCharts = async () => {
  
  // limpia estados
  eficienciaGaugeOptions.value = null
  eficienciaRecommendedGaugeOptions.value = null
  eficienciaAyerHydroponicGaugeOptions.value = null
  eficienciaHoyHydroponicGaugeOptions.value = null
  hoyEfficiencyMessage.value = null

  // ===== HIDROPÓNICO =====
  if (hasHydroponicSensors.value) {
    
    try {
      const hydro = await fetchHydroponicEfficiencyData()
      const GaugeH  = typeof RiegoGaugeHidro  === 'function' ? RiegoGaugeHidro  : RiegoGauge
      const Gauge4H = typeof Riego4GaugeHidro === 'function' ? Riego4GaugeHidro : Riego4Gauge

      if (hydro) {
        // Últimos 7 días - Porcentaje de drenaje
        const last7 = hydro.efficiency_last_7_days?.value ?? CONFIG.DEFAULT_EFFICIENCY
        eficienciaGaugeOptions.value = new GaugeH(last7).options

        // Últimos 7 días - Drenaje Recomendado
        const recoEff = hydro.efficiency_recommended?.value ?? CONFIG.DEFAULT_AGROAIR
        eficienciaRecommendedGaugeOptions.value = new Gauge4H(recoEff).options

        // Ayer
        const yesterdayVal = hydro.efficiency_yesterday?.value ?? CONFIG.DEFAULT_EFFICIENCY
        eficienciaAyerHydroponicGaugeOptions.value = new GaugeH(yesterdayVal).options

        // Hoy (datos en tiempo real)
        const todayVal = hydro.efficiency_today?.value
        if (todayVal !== null && todayVal !== undefined) {
          eficienciaHoyHydroponicGaugeOptions.value = new GaugeH(todayVal).options
          hoyEfficiencyMessage.value = null
        } else {
          eficienciaHoyHydroponicGaugeOptions.value = null
          hoyEfficiencyMessage.value = 'No hay datos disponibles para hoy'
        }
      } else {
        // Fallback con valores por defecto
        const eff = CONFIG.DEFAULT_EFFICIENCY
        eficienciaGaugeOptions.value = new GaugeH(eff).options
        eficienciaRecommendedGaugeOptions.value = new Gauge4H(CONFIG.DEFAULT_AGROAIR).options
        eficienciaAyerHydroponicGaugeOptions.value = new GaugeH(eff).options
        eficienciaHoyHydroponicGaugeOptions.value = null
        hoyEfficiencyMessage.value = 'Error al cargar datos de drenaje hidropónico'
      }
    } catch (error) {
      // En caso de error, usar valores por defecto
      const GaugeH  = typeof RiegoGaugeHidro  === 'function' ? RiegoGaugeHidro  : RiegoGauge
      const Gauge4H = typeof Riego4GaugeHidro === 'function' ? Riego4GaugeHidro : Riego4Gauge
      const eff = CONFIG.DEFAULT_EFFICIENCY
      
      eficienciaGaugeOptions.value = new GaugeH(eff).options
      eficienciaRecommendedGaugeOptions.value = new Gauge4H(CONFIG.DEFAULT_AGROAIR).options
      eficienciaAyerHydroponicGaugeOptions.value = new GaugeH(eff).options
      eficienciaHoyHydroponicGaugeOptions.value = null
      hoyEfficiencyMessage.value = 'Error al cargar datos de drenaje hidropónico'
    }
    return // Salir aquí para no ejecutar la lógica de parcela
  }

  // ===== SOLO PARCELA SI NO HAY HIDRO =====
  if (irrigationData.value && irrigationData.value.length > 0) {
    
    const totals = irrigationData.value.reduce((acc, d) => {
      acc.ETc_RIA_daily += +(d.ETc_RIA_daily || 0)
      acc.recommended   += +(d.irrigation_applied_recommended_daily || 0)
      acc.applied       += +(d.irrigation_applied || 0)
      // NUEVO: Acumular eficiencias del backend
      acc.efficiency_daily += +(d.irrigation_efficiency_daily || 0)
      acc.efficiency_aemet += +(d.irrigation_efficiency_AEMET_daily || 0)
      acc.count += 1
      return acc
    }, { 
      ETc_RIA_daily: 0, 
      recommended: 0, 
      applied: 0, 
      efficiency_daily: 0, 
      efficiency_aemet: 0,
      count: 0 
    })

    // MEJORA: Usar directamente irrigation_efficiency_daily del backend si está disponible
    if (totals.count > 0 && totals.efficiency_daily > 0) {
      // Promedio de las eficiencias diarias
      const avgEfficiency = Math.round(totals.efficiency_daily / totals.count)
      eficienciaGaugeOptions.value = new RiegoGauge(Math.min(100, avgEfficiency)).options
    } else if (totals.applied > 0) {
      // Fallback: calcular desde ETc y riego aplicado
      const effParcela = Math.min(100, Math.round((totals.ETc_RIA_daily / totals.applied) * 100))
      eficienciaGaugeOptions.value = new RiegoGauge(effParcela).options
    } else {
      // Sin datos suficientes, usar eficiencia por defecto
      eficienciaGaugeOptions.value = new RiegoGauge(CONFIG.DEFAULT_EFFICIENCY).options
    }

    // MEJORA: Usar irrigation_efficiency_AEMET_daily para la recomendada
    if (totals.count > 0 && totals.efficiency_aemet > 0) {
      const avgAemetEfficiency = Math.round(totals.efficiency_aemet / totals.count)
      eficienciaRecommendedGaugeOptions.value = new Riego4Gauge(Math.min(100, avgAemetEfficiency)).options
    } else if (totals.recommended > 0) {
      // Fallback: calcular desde ETc y riego recomendado
      const effReco = Math.min(100, Math.round((totals.ETc_RIA_daily / totals.recommended) * 100))
      eficienciaRecommendedGaugeOptions.value = new Riego4Gauge(effReco).options
    } else {
      // Sin datos suficientes, usar eficiencia por defecto
      eficienciaRecommendedGaugeOptions.value = new Riego4Gauge(CONFIG.DEFAULT_AGROAIR).options
    }
  }
}

/**
 * Obtiene los datos de eficiencia/drenaje hidropónico del backend
 * Retorna:
 * - efficiency_today: Drenaje en tiempo real (hoy)
 * - efficiency_yesterday: Drenaje de ayer
 * - efficiency_last_7_days: Drenaje promedio últimos 7 días
 * - efficiency_recommended: Drenaje recomendado
 */
const fetchHydroponicEfficiencyData = async () => {
  if (!hasHydroponicSensors.value) return null

  try {
    const resp = await DataService.requestHydroponicEfficiency(farmland.value.code)
    const data = resp?.data ?? {}

    // Normaliza valores a 0-100
    const toNum = v => {
      if (v == null) return null
      let num = typeof v === 'string' ? parseFloat(v.replace('%', '').trim()) : +v
      if (!isFinite(num)) return null
      // Si el valor está entre 0 y 1, convertir a porcentaje
      if (num > 0 && num <= 1) num = num * 100
      return Math.max(0, Math.min(100, Math.round(num)))
    }

    // Procesar efficiency_today (puede ser null si no hay datos)
    const todayValue = toNum(data.efficiency_today?.value)
    
    return {
      efficiency_today: {
        value: todayValue,
        date: data.efficiency_today?.date ?? null
      },
      efficiency_yesterday: {
        value: toNum(data.efficiency_yesterday?.value) ?? CONFIG.DEFAULT_EFFICIENCY,
        date: data.efficiency_yesterday?.date ?? null
      },
      efficiency_last_7_days: {
        value: toNum(data.efficiency_last_7_days?.value) ?? CONFIG.DEFAULT_EFFICIENCY,
        date_range: data.efficiency_last_7_days?.date_range ?? null
      },
      efficiency_recommended: {
        value: toNum(data.efficiency_recommended?.value) ?? CONFIG.DEFAULT_AGROAIR,
        date: data.efficiency_recommended?.date ?? null
      }
    }
  } catch (e) {
    // Fallback con datos por defecto
    return {
      efficiency_today: { value: null, date: null },
      efficiency_yesterday: { value: CONFIG.DEFAULT_EFFICIENCY, date: null },
      efficiency_last_7_days: { value: CONFIG.DEFAULT_EFFICIENCY, date_range: null },
      efficiency_recommended: { value: CONFIG.DEFAULT_AGROAIR, date: null }
    }
  }
}

// Normaliza números 0–100, aceptando "45", "45%", 0–1, etc.
const clamp01to100 = v => {
  if (v == null || v === '') return null
  let n = typeof v === 'string' ? v.replace('%','').trim() : v
  n = Number(n)
  if (!isFinite(n)) return null
  if (n > 0 && n <= 1) n = n * 100 // si viene 0–1, escalar
  return Math.max(0, Math.min(100, Math.round(n)))
}

// Busca exacto por varias claves posibles
const findByKeys = (obj, keys) => {
  for (const k of keys) {
    const v = obj?.[k]?.value ?? obj?.[k]
    const c = clamp01to100(v)
    if (c != null) return c
  }
  return null
}

// Búsqueda “suave” por substrings (efficien*, agroair*, drain*, drenaj*)
const findLoose = (obj, wantDrain = false) => {
  const entries = Object.entries(obj || {})
  const score = k =>
    (/_last_?7/i.test(k) ? 3 : 0) +
    (/reco|recom/i.test(k) ? 2 : 0) +
    (/today|hoy/i.test(k) ? 1 : 0)

  let best = null, bestScore = -1
  for (const [k, v] of entries) {
    const key = k.toLowerCase()
    const isDrain = /drain|drenaj/.test(key)
    const isEff   = /effic|eficien/.test(key) || /agroair/.test(key)
    if (wantDrain ? isDrain : isEff) {
      const raw = v?.value ?? v
      const c = clamp01to100(raw)
      if (c != null) {
        const s = score(k)
        if (s > bestScore) { best = c; bestScore = s }
      }
    }
  }
  return best
}

const getZoneCenter = (zone) => {
  return {
    lat: (zone.latitude1 + zone.latitude2 + zone.latitude3 + zone.latitude4) / 4,
    lng: (zone.longitude1 + zone.longitude2 + zone.longitude3 + zone.longitude4) / 4
  }
}

const getZoneLabelPosition = (zone) => {
  const latitudes = [zone.latitude1, zone.latitude2, zone.latitude3, zone.latitude4]
  const longitudes = [zone.longitude1, zone.longitude2, zone.longitude3, zone.longitude4]

  const minLat = Math.min(...latitudes)
  const maxLat = Math.max(...latitudes)
  const minLng = Math.min(...longitudes)
  const maxLng = Math.max(...longitudes)

  const latOffset = (maxLat - minLat) * 0.4
  const lngOffset = (maxLng - minLng) * 0.1

  return {
    lat: minLat + latOffset,
    lng: maxLng - lngOffset
  }
}

const getBorderColor = (color) => {
  const colorMap = {
    [COLORS.IRRIGATED]: '#2e7d32',
    [COLORS.NOT_IRRIGATED]: '#c62828',
    [COLORS.NO_DATA]: '#e65100',
    [COLORS.DEFAULT_POLYGON]: COLORS.DEFAULT_STROKE
  }
  return colorMap[color] || '#333333'
}

const getZoneIcon = (zone) => {
  const backgroundColor = '#808080'
  const borderColor = getBorderColor(backgroundColor)
  const zoneLabel = `Z ${String(zone.idMapa || zone.id)}`

  const height = 22
  const paddingX = 14
  const charW = 9
  const minWidth = 28
  let width = Math.max(minWidth, paddingX + zoneLabel.length * charW)
  width = Math.round(width)
  const radius = Math.round(height / 2)
  const textY = Math.round(height * 0.7)

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">
    <rect width="${width}" height="${height}" rx="${radius}" fill="${backgroundColor}" stroke="${borderColor}" stroke-width="2"/>
    <text x="${width / 2}" y="${textY}" text-anchor="middle" fill="white"
      font-family="Arial, sans-serif" font-size="12" font-weight="bold">${zoneLabel}</text>
  </svg>`

  return {
    url: 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent(svg),
    scaledSize: { width, height },
    anchor: { x: Math.round(width / 2), y: Math.round(height / 2) }
  }
}

const getZoneIrrigationIcon = (zone) => {
  let volume = zoneYesterdayVolumes.value[zone.id]
  if (!Number.isFinite(volume)) volume = 0
  const volumeText = volume > 0 ? String(Math.round(volume)) : '0'

  const backgroundColor = zone.polygonColor || COLORS.DEFAULT_POLYGON
  const borderColor = getBorderColor(backgroundColor)
  const textColor = '#ffffff'

  const height = 24
  const paddingX = 16
  const charW = 9
  const minWidth = 34
  let width = Math.max(minWidth, paddingX + volumeText.length * charW)
  width = Math.round(width)
  const radius = Math.round(height / 2)
  const textY = Math.round(height * 0.75)
  const fontSize = height - 4

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">
    <rect width="${width}" height="${height}" rx="${radius}" fill="${backgroundColor}" stroke="${borderColor}" stroke-width="2"/>
    <text x="${width / 2}" y="${textY}" text-anchor="middle" fill="${textColor}"
      font-family="Arial, sans-serif" font-size="${fontSize}" font-weight="bold">${volumeText}</text>
  </svg>`

  return {
    url: 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent(svg),
    scaledSize: { width, height },
    anchor: { x: Math.round(width / 2), y: Math.round(height / 2) }
  }
}

const IndicatorLink = (zone) => {
  router.push({
    name: 'indicators',
    params: {
      farmland: farmland.value.code,
      zone: zone.id
    }
  })
}

const checkZoneCoordinates = (zone) => {
  const hasCoords = zone.latitude1 && zone.longitude1 && zone.latitude2 && zone.longitude2 && zone.latitude3 && zone.longitude3 && zone.latitude4 && zone.longitude4
  if (!hasCoords) {
  } else {
  }
  return hasCoords
}
</script>