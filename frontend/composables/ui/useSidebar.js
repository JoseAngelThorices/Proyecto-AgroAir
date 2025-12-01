import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useFarmlandsStore } from '@/stores/farmlands'

export default function useSidebar(emit) {
  const farmlandsStore = useFarmlandsStore()
  const route = useRoute()

  const logoAgroairRef = '/media/icon/agroairbarra.png'
  const whatsappNumber = ref('')

  const farmland = computed(() => farmlandsStore.selectedFarmland || {})

  const isSelectionPage = computed(() =>
    route.name === 'farmland-selection' || route.name === 'home'
  )

  const hasFarmland = computed(() =>
    !isSelectionPage.value && !!farmland.value.code
  )

  const farmlandCode = computed(() =>
    isSelectionPage.value ? null : farmland.value.code || null
  )

  const firstZoneId = computed(() => {
    const zones = farmlandsStore.zones || []
    return zones.length ? zones[0].id : null
  })

  const hasRiego = computed(() =>
    hasFarmland.value && firstZoneId.value !== null
  )

  const whatsHref = computed(() => {
    const base = 'https://wa.me/644010320'
    return whatsappNumber.value ? base + whatsappNumber.value : base
  })

  const closeSidebar = () => emit('close')

  const onGoHome = () => closeSidebar()

  const notifySelectFarm = () => {
    alert('Primero selecciona una finca para acceder a Zonas, Sensores o Riego.')
    closeSidebar()
  }

  return {
    logoAgroairRef,
    whatsHref,
    hasFarmland,
    farmlandCode,
    firstZoneId,
    hasRiego,
    onGoHome,
    notifySelectFarm,
    closeSidebar
  }
}
