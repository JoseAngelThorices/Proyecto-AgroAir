<template>
  <div class="farmland-selector-page">
    <FarmlandSearchBar
      v-model="searchText"
      :placeholder="t('Buscar')"
      @clear="onClearSearch"
    />

    <template v-if="loading">
      <FarmlandLoading />
    </template>

    <template v-else>
      <FarmlandEmptyState v-if="!filteredFarmlands.length && searchText" />
      <FarmlandList
        v-else
        :farmlands="filteredFarmlands"
        :selected-farmland-code="selectedFarmlandCode"
        @select="onSelectFarmland"
      />
    </template>
  </div>
</template>

<script setup>
import { useFarmlandSelection } from '@/composables/ui/useFarmlandSelection'
import { onBeforeUnmount, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { FarmlandEmptyState, FarmlandList, FarmlandLoading, FarmlandSearchBar } from './components'

const { t } = useI18n()

const {
  searchText,
  filteredFarmlands,
  selectedFarmlandCode,
  loading,
  onClearSearch,
  onSelectFarmland,
} = useFarmlandSelection()

let originalBodyPadding = ''
onMounted(() => {
  const app = document.getElementById('app')
  if (app && app.style.paddingBottom) app.style.paddingBottom = ''
  originalBodyPadding = document.body?.style?.paddingBottom || ''
  document.body.style.paddingBottom = '0px'
})
onBeforeUnmount(() => {
  document.body.style.paddingBottom = originalBodyPadding
})
</script>
