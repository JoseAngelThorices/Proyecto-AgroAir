<template>
  <div class="map-irrigation-icons-layer" />
</template>

<script setup>
import { inject, watch } from 'vue'

const isReady = inject('isReady', null)
const mapData = inject('mapData', null)
const zoneYesterdayVolumes = inject('zoneYesterdayVolumes', {})

watch(
  () => isReady?.value,
  (ready) => {
    if (ready && mapData?.updateMarkers) {
      mapData.updateMarkers()
    }
  },
  { immediate: true }
)

watch(
  () => zoneYesterdayVolumes,
  () => {
    if (isReady?.value && mapData?.updateMarkers) {
      mapData.updateMarkers()
    }
  },
  { deep: true }
)
</script>

<style scoped>
.map-irrigation-icons-layer {
  pointer-events: none;
}
</style>
