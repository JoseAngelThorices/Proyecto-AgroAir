import { useFarmlandsStore } from '@/stores/farmlands'
import { computed, nextTick, ref } from 'vue'
// ⬇️ filtro desde services/selectionfarmland
import { useFarmlandSelectionActions } from '@/composables/ui/useFarmlandSelectionActions'
import { filterFarmlands } from '@/services/selectionfarmland/farmlandFilter'

export function useFarmlandSelection () {
  const farmlandsStore = useFarmlandsStore()
  const { selectFarmlandByCode } = useFarmlandSelectionActions()

  const searchText = ref('')
  const loading = ref(false)
  const inputRef = ref(null)

  const farmlands = computed(() =>
    Array.isArray(farmlandsStore.farmlands) ? farmlandsStore.farmlands : []
  )

  const filteredFarmlands = computed(() =>
    filterFarmlands(farmlands.value, searchText.value)
  )

  const selectedFarmlandCode = computed(() => farmlandsStore.selectedFarmlandCode)

  function onClearSearch () {
    searchText.value = ''
    nextTick(() => inputRef.value?.focus?.())
  }

  function onSelectFarmland (code) {
    return selectFarmlandByCode(code, farmlands.value)
  }

  return {
    searchText,
    loading,
    filteredFarmlands,
    selectedFarmlandCode,
    inputRef,
    onClearSearch,
    onSelectFarmland,
  }
}
