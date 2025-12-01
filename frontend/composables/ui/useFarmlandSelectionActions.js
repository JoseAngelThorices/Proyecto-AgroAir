import { useRouter } from 'vue-router'
import { useFarmlandsStore } from '@/stores/farmlands'
import farmlandsService from '@/services/farmlands'

/**
 * Acciones que implican navegación / cargas remotas.
 */
export function useFarmlandSelectionActions () {
  const router = useRouter()
  const farmlandsStore = useFarmlandsStore()

  async function selectFarmlandByCode (code, farmlands) {
    const f = (farmlands || []).find(x => x.code === code)
    if (!f) return

    try {
      // carga completa de la finca (rellena zonas en el store)
      await farmlandsService.fetchFarmland(code)

      const zones = farmlandsStore.zones
      if (f.premium) {
        router.push({ name: 'farmland', params: { farmland: code } })
      } else {
        if (zones?.length) {
          const firstZoneId = zones[0].id
          router.push(`/farmland/${code}/zones/${firstZoneId}/indicator`)
        } else {
          router.push({ name: 'farmland', params: { farmland: code } })
        }
      }
    } catch (e) {
      // Fallback de navegación
      router.push({ name: 'farmland', params: { farmland: code } })
    }
  }

  return { selectFarmlandByCode }
}
