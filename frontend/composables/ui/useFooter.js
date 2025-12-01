import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import { useFarmlandsStore } from '@/stores/farmlands'

export default function useFooter() {
  const { t } = useI18n()
  const route = useRoute()
  const farmlandsStore = useFarmlandsStore()

  const icons = {
    map: '/media/icon/map.png',
    zonas: '/media/icon/zonas.png',
    sensor: '/media/icon/sensor.png',
    logout: '/media/icon/logout.png'
  }

  const farmland = computed(() => farmlandsStore.selectedFarmland || {})
  const zones = computed(() => farmlandsStore.zones || [])
  const selectedZone = computed(() => farmlandsStore.selectedZone || {})

  const routeFarmland = computed(() => route.params?.farmland ?? '')
  const routeZone = computed(() => route.params?.zone ?? '')

  const isFarmlandSelection = computed(() => {
    if (route.params?.farmland) return false
    const n = String(route.name || '')
    const p = String(route.path || '')
    return /farmland.*select/i.test(n)
        || /farmland.*select/i.test(p)
        || /\/(fincas|farmland[s]?)(\/|$)/i.test(p)
        || ['home','fincas'].includes(n)
  })

  const farmlandCode = computed(() =>
    routeFarmland.value || farmland.value.code || ''
  )

  const zoneCode = computed(() =>
    routeZone.value ||
    selectedZone.value.id ||
    (zones.value.length ? zones.value[0].id : '')
  )

  const canGoZones = computed(() =>
    !!farmland.value.code && !isFarmlandSelection.value && farmland.value.premium
  )

  const canGoSensors = computed(() =>
    !!farmland.value.code && !isFarmlandSelection.value
  )

  const canGoRiego = computed(() =>
    !!farmlandCode.value && !!zoneCode.value && !isFarmlandSelection.value
  )

  const riegoPath = computed(() =>
    `/farmland/${encodeURIComponent(farmlandCode.value)}/zones/${encodeURIComponent(zoneCode.value)}/indicator`
  )

  return {
    t,
    icons,
    farmland,
    canGoZones,
    canGoSensors,
    canGoRiego,
    riegoPath
  }
}
