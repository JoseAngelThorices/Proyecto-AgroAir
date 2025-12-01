import { computed } from 'vue'
import { useFarmlandsStore } from '@/stores/farmlands'

export function useFarmlandData () {
  const s = useFarmlandsStore()
  return {
    farmlands: computed(() => s.farmlands || []),
    zones: computed(() => s.zones || []),
    selectedFarmlandCode: computed(() => s.selectedFarmlandCode),
  }
}
