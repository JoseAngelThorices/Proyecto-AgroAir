import { computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useFarmlandsStore } from '@/stores/farmlands'

export default function useHeader() {
  const route = useRoute()
  const farmlandsStore = useFarmlandsStore()

  const farmland = computed(() => farmlandsStore.selectedFarmland || {})

  const farmlandCode = computed(() =>
    farmland.value.code ||
    route.params.farmland ||
    null
  )

  const useCameraIcon = computed(() => {
    const rn = (route?.name || '').toString()
    const hasFarm = !!farmlandCode.value
    const pages = ['farmland', 'sensors', 'farmland-zone-indicator', 'riego']
    return hasFarm && pages.includes(rn)
  })

  const pageTitle = computed(() => {
    const metaTitle = route?.meta?.title
    if (metaTitle) return metaTitle

    const name = (route?.name || '').toString().toLowerCase()
    if (name.includes('riego')) return 'Riego'
    if (name.includes('nutrient')) return 'Nutrientes'
    if (name.includes('cultivo')) return 'Cultivo'
    if (name.includes('suelo')) return 'Suelo'
    if (name.includes('sensor')) return 'Sensores'

    switch (route?.name) {
      case 'home': return 'Fincas'
      case 'farmland': return 'Zonas'
      case 'groups': return 'Grupos'
      case 'reports': return 'Informes'
      case 'climate': return 'Clima'
      case 'farmland-zone-indicator': return 'Riego'
      default: return 'Fincas'
    }
  })

  const onHeaderIconClick = () => {
  const name = (route?.name || '').toString()

    // NO permitir usar cámara en selección de fincas
    const isFarmlandSelection =
      name === 'home' ||
      name.includes('farmland-select') ||
      name.includes('selector') ||
      !farmlandCode.value

    if (isFarmlandSelection) {
      return
    }

    // Si todo OK -> abre modal
    window.dispatchEvent(new CustomEvent('open-camera-modal'))
  }

  watch(() => route.path, () => {
    document.title = `${pageTitle.value} · AgroAir`
  })

  return {
    pageTitle,
    useCameraIcon,
    onHeaderIconClick
  }
}
