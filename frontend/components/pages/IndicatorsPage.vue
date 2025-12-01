<template>
  <div class="indicators-page">
    <!-- HEADER DE NAVEGACIÓN TEMPORAL -->
    <div v-if="display_premium !== 'none' || display_free === 'initial'" class="time-navigation-header">
      <div v-if="display_reco !== 'none' && farmland && farmland.premium" class="nav-button" @click="headerbar(1)">
        <button :class="{ active: active_reco }">Reco</button>
      </div>
      <div v-if="display_ayer !== 'none' && farmland && farmland.premium" class="nav-button" @click="headerbar(4)">
        <button :class="{ active: active_ayer }">Ayer</button>
      </div>
      <div v-if="display_semana !== 'none' && farmland && farmland.premium" class="nav-button" @click="headerbar(2)">
        <button :class="{ active: active_semana }">7 días</button>
      </div>
      <div v-if="display_mes !== 'none'" class="nav-button" @click="headerbar(5)">
        <button :class="{ active: active_mes }">Mes</button>
      </div>
      <div v-if="display_total !== 'none'" class="nav-button" @click="headerbar(3)">
        <button :class="{ active: active_total }">{{ farmland && !farmland.premium ? 'Anual' : 'Total' }}</button>
      </div>
    </div>

    <!-- ESTADO: CARGANDO -->
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner">
        <div class="spinner"></div>
        <p class="loading-text">Cargando datos...</p>
      </div>
    </div>

    <!-- ESTADO: SIN DATOS -->
    <div v-else-if="!hasIndicatorData" class="no-data-state">
      <div class="no-data-content">
        <div class="no-data-icon">📊</div>
        <div class="no-data-text">
          <h3>No hay campañas activas ni datos de indicadores disponibles</h3>
          <p>
            Los sensores están configurados correctamente, pero no hay datos de indicadores
            calculados para esta zona. Esto puede deberse a que no existe una campaña activa
            o a que aún no se han generado los indicadores.
          </p>
        </div>
      </div>
    </div>

    <!-- ESTADO: CON DATOS -->
    <div v-else :class="['indicators-content', (farmland && !farmland.premium) ? 'not-premium' : '']">
      <riego-indicator-page
        v-show="display_riego === 'true' || display_riego === 'inherit'"
      />
      <nutrientes-indicator-page
        v-show="display_nutrientes === 'true' || display_nutrientes === 'inherit'"
      />
      <cultivo-indicator-page
        v-show="display_cultivo === 'true' || display_cultivo === 'inherit'"
      />
      <suelo-indicator-page
        v-show="display_suelo === 'true' || display_suelo === 'inherit'"
      />
      <sensor-page
        v-show="display_sensores === 'true' || display_sensores === 'inherit'"
      />
    </div>

    <!-- Notification Modal -->
    <notification-modal
      :show="notification.show"
      :type="notification.type"
      :title="notification.title"
      :message="notification.message"
      @close="closeNotification"
    />
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeMount, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import DataService from '../../services/farmlands'
import { useFarmlandsStore } from '../../stores/farmlands'
import NotificationModal from '../widgets/NotificationModal.vue'
import CultivoIndicatorPage from './indicators/CultivoIndicatorsPage.vue'
import NutrientesIndicatorPage from './indicators/NutrientesIndicatorsPage.vue'
import RiegoIndicatorPage from './indicators/RiegoIndicatorsPage.vue'
import SueloIndicatorPage from './indicators/SueloIndicatorsPage.vue'

//  Pinia events store
import { useEventsStore } from '../../stores/events'
const events = useEventsStore()

const route = useRoute()
const farmlandsStore = useFarmlandsStore()

const farmland = computed(() => farmlandsStore.selectedFarmland)
const zones = computed(() => farmlandsStore.zones)

// prioriza params de la URL
const farmlandCode = computed(() => {
  return (route.params && route.params.farmland)
    ? route.params.farmland
    : (farmland.value && farmland.value.code) ? farmland.value.code : ''
})

const zoneCode = computed(() => {
  return (route.params && route.params.zone)
    ? route.params.zone
    : (zones.value && zones.value.length ? (zones.value[0].id || zones.value[0].code) : '')
})

// State - data() migrado a ref()
const display_reco = ref('')
const display_ayer = ref('')
const display_semana = ref('')
const display_mes = ref('true')
const display_total = ref('')
const display_premium = ref('initial')
const display_free = ref('initial')

const active_reco = ref('true')
const active_ayer = ref('')
const active_semana = ref('')
const active_mes = ref('')
const active_total = ref('')

const active_riego = ref('true')
const active_ce = ref('')
const active_nutrientes = ref('')
const active_cultivo = ref('')
const active_suelo = ref('')
const active_sensores = ref('')

const display_riego = ref('true')
const display_ce = ref('none')
const display_nutrientes = ref('none')
const display_cultivo = ref('none')
const display_suelo = ref('none')
const display_sensores = ref('none')

const initialZone = ref(null)
const indicators = ref([])
const type = ref(null)
const originalBodyPadding = ref('')
const hasIndicatorData = ref(false)
const loading = ref(false)

const showModal = ref(false)
const notification = ref({
  show: false,
  type: 'success',
  title: '',
  message: ''
})

const currentType = ref(1)

// Computed
const initialZoneComputed = computed(() => {
  return route.params && route.params.zone ? route.params.zone : ''
})

// Watchers
watch(() => route.params.farmland, () => {
  loadFromRoute()
})

watch(() => route.params.zone, (z) => {
  initialZone.value = z
  loadFromRoute()
})

// Methods
const loadFromRoute = () => {
  loading.value = true
  const f = farmlandCode.value
  const z = zoneCode.value
  if (!f || !z) {
    loading.value = false
    indicators.value = []
    return
  }

  // Cargar con tipo 3 (Total) y luego filtrar con headerbar/bottonbar
  DataService.getFarmlandIndicator(f, z, 3)
    .then((r) => {
      indicators.value = r.data || []
      hasIndicatorData.value = indicators.value.length > 0
      loading.value = false

      // 🔁 Emitir por Pinia events
      events.emit('hasIndicatorData', hasIndicatorData.value)

      if (hasIndicatorData.value) {
        events.emit('change', { type: currentType.value, data: indicators.value })
        events.emit('indicators', indicators.value)

        nextTick(() => {
          events.emit('change', { type: currentType.value, data: indicators.value })
        })
      }
    })
    .catch(() => {
      indicators.value = []
      hasIndicatorData.value = false
      loading.value = false
      events.emit('hasIndicatorData', hasIndicatorData.value)
    })
}

// ====== BOTONERA INFERIOR (riego / ce / nutrientes / …) ======
const bottonbar = (id) => {
  if (id === 1) {
    display_reco.value = 'inherit'
    display_ayer.value = 'inherit'
    display_semana.value = 'inherit'
    display_mes.value = 'inherit'
    display_total.value = 'inherit'

    if (farmland.value && !farmland.value.premium) {
      active_reco.value = ''
      active_ayer.value = ''
      active_semana.value = ''
      active_mes.value = 'true'
      active_total.value = ''
      currentType.value = 5
    } else {
      active_reco.value = 'true'
      active_ayer.value = ''
      active_semana.value = ''
      active_mes.value = ''
      active_total.value = ''
      currentType.value = 1
    }

    active_riego.value = 'true'
    active_ce.value = ''
    active_nutrientes.value = ''
    active_cultivo.value = ''
    active_suelo.value = ''

    display_riego.value = 'inherit'
    display_ce.value = 'none'
    display_nutrientes.value = 'none'
    display_cultivo.value = 'none'
    display_suelo.value = 'none'
    display_sensores.value = 'none'

    if (indicators.value && indicators.value.length > 0) {
      events.emit('change', { type: currentType.value, data: indicators.value })
    }
  } else if (id === 2 && farmland.value.premium) {
    display_reco.value = 'none'
    display_ayer.value = 'none'
    display_semana.value = 'none'
    display_mes.value = 'none'
    display_total.value = 'inherit'
    active_reco.value = ''
    active_ayer.value = ''
    active_semana.value = ''
    active_mes.value = ''
    active_total.value = 'true'
    active_riego.value = ''
    active_ce.value = 'true'
    active_nutrientes.value = ''
    active_cultivo.value = ''
    active_suelo.value = ''
    display_riego.value = 'none'
    display_ce.value = 'inherit'
    display_nutrientes.value = 'none'
    display_cultivo.value = 'none'
    display_suelo.value = 'none'
    display_sensores.value = 'none'
  } else if (id === 3 && farmland.value.premium) {
    display_reco.value = 'none'
    display_ayer.value = 'none'
    display_semana.value = 'none'
    display_mes.value = 'none'
    display_total.value = 'inherit'
    active_reco.value = ''
    active_ayer.value = ''
    active_semana.value = ''
    active_mes.value = ''
    active_total.value = 'true'
    active_riego.value = ''
    active_ce.value = ''
    active_nutrientes.value = 'true'
    active_cultivo.value = ''
    active_suelo.value = ''
    display_riego.value = 'none'
    display_ce.value = 'none'
    display_nutrientes.value = 'inherit'
    display_cultivo.value = 'none'
    display_suelo.value = 'none'
    display_sensores.value = 'none'
  } else if (id === 4 && farmland.value.premium) {
    display_reco.value = 'none'
    display_ayer.value = 'none'
    display_semana.value = 'none'
    display_mes.value = 'none'
    display_total.value = 'inherit'
    active_reco.value = ''
    active_ayer.value = 'true'
    active_semana.value = ''
    active_mes.value = ''
    active_total.value = ''
    events.emit('change', { type: id, data: indicators.value })
    display_riego.value = 'none'
    display_ce.value = 'none'
    display_nutrientes.value = 'none'
    display_cultivo.value = 'inherit'
    display_suelo.value = 'none'
    display_sensores.value = 'none'
  } else if (id === 5 && farmland.value.premium) {
    display_reco.value = 'none'
    display_ayer.value = 'none'
    display_semana.value = 'inherit'
    display_mes.value = 'none'
    display_total.value = 'none'
    active_reco.value = ''
    active_ayer.value = ''
    active_semana.value = 'true'
    active_mes.value = ''
    active_total.value = ''
    active_riego.value = ''
    active_ce.value = ''
    active_nutrientes.value = ''
    active_cultivo.value = ''
    active_suelo.value = 'true'
    display_riego.value = 'none'
    display_ce.value = 'none'
    display_nutrientes.value = 'none'
    display_cultivo.value = 'none'
    display_suelo.value = 'inherit'
    display_sensores.value = 'none'
  } else if (id === 6) {
    display_reco.value = 'none'
    display_ayer.value = 'none'
    display_semana.value = 'none'
    display_mes.value = 'none'
    display_total.value = 'none'
    active_reco.value = ''
    active_ayer.value = ''
    active_semana.value = ''
    active_mes.value = ''
    active_total.value = ''
    active_riego.value = ''
    active_ce.value = ''
    active_nutrientes.value = ''
    active_cultivo.value = ''
    active_suelo.value = 'none'
    display_riego.value = 'none'
    display_ce.value = 'none'
    display_nutrientes.value = 'none'
    display_cultivo.value = 'none'
    display_suelo.value = 'none'
    display_sensores.value = 'inherit'
  }
}

// ====== HEADER (botones Reco / Ayer / 7 días / Mes / Total) ======
const headerbar = (id) => {
  if (id === 1 && farmland.value.premium) {
    active_reco.value = 'true'
    active_ayer.value = ''
    active_semana.value = ''
    active_mes.value = ''
    active_total.value = ''
    currentType.value = id
    events.emit('change', { type: id, data: indicators.value })
  } else if (id === 2 && farmland.value.premium) {
    active_reco.value = ''
    active_ayer.value = ''
    active_semana.value = 'true'
    active_mes.value = ''
    active_total.value = ''
    currentType.value = id
    events.emit('change', { type: id, data: indicators.value })
  } else if (id === 3) {
    active_reco.value = ''
    active_ayer.value = ''
    active_semana.value = ''
    active_mes.value = ''
    active_total.value = 'true'
    currentType.value = id
    events.emit('change', { type: id, data: indicators.value })
  } else if (id === 4 && farmland.value.premium) {
    active_reco.value = ''
    active_ayer.value = 'true'
    active_semana.value = ''
    active_mes.value = ''
    active_total.value = ''
    currentType.value = id
    events.emit('change', { type: id, data: indicators.value })
  } else if (id === 5) {
    active_reco.value = ''
    active_ayer.value = ''
    active_semana.value = ''
    active_mes.value = 'true'
    active_total.value = ''
    currentType.value = id
    events.emit('change', { type: id, data: indicators.value })
  }
}

// ====== Modal Ayuda ======
const showHelpModal = () => { showModal.value = true }
const closeHelpModal = () => { showModal.value = false }

// ====== Cámara ======
const handleCameraUploadEvent = (eventData) => {
  if (eventData.success) {
    showSuccessNotification(eventData)
  } else {
    showErrorNotification(eventData)
  }
}

const showSuccessNotification = (eventData) => {
  const photoTypeText = eventData.photoType === 'evolution' ? 'cobertura vegetal' : 'contador'
  notification.value = {
    show: true,
    type: 'success',
    title: 'Foto subida correctamente',
    message: `La foto de ${photoTypeText} se ha guardado exitosamente.`
  }
  setTimeout(() => { closeNotification() }, 5000)
}

const showErrorNotification = (eventData) => {
  notification.value = {
    show: true,
    type: 'error',
    title: 'Error al subir foto',
    message: eventData.error || 'Ha ocurrido un error al subir la foto. Por favor, inténtalo de nuevo.'
  }
  setTimeout(() => { closeNotification() }, 5000)
}

const closeNotification = () => { notification.value.show = false }

// Lifecycle hooks
onBeforeMount(() => {
  if (route.params.zone) initialZone.value = route.params.zone

  if (!farmland.value || !farmland.value.premium) {
    display_premium.value = 'none'
    display_free.value = 'initial'
    currentType.value = 5  // Mes para no premium
    active_mes.value = 'true'
    active_reco.value = ''
  } else {
    display_premium.value = 'initial'
    display_free.value = 'none'
    currentType.value = 1  // Reco para premium
    active_reco.value = 'true'
    active_mes.value = ''
  }
})

let stopCamera
onMounted(() => {
  // limpiar padding-bottom heredado
  const appElement = document.getElementById('app')
  if (appElement && appElement.style.paddingBottom) appElement.style.paddingBottom = ''

  const bodyElement = document.body
  if (bodyElement) {
    originalBodyPadding.value = bodyElement.style.paddingBottom || ''
    bodyElement.style.paddingBottom = '0px'
  }

  loadFromRoute()

  // 🔁 eventos cámara con Pinia events
  stopCamera = events.on('camera-uploaded', handleCameraUploadEvent)
})

onBeforeUnmount(() => {
  const bodyElement = document.body
  if (bodyElement && originalBodyPadding.value !== undefined) {
    bodyElement.style.paddingBottom = originalBodyPadding.value
  }
  // desuscribir eventos
  stopCamera && stopCamera()
})

// Expose methods for child components
defineExpose({
  showHelpModal,
  bottonbar
})
</script>