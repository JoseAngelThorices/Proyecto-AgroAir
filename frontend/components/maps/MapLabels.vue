<template>
  <div class="map-labels-layer" />
</template>

<script setup>
import { inject, watch } from 'vue'

const isReady = inject('isReady', null)
const mapData = inject('mapData', null)
const mapUI = inject('mapUI', null)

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
  () => mapUI?.currentZoom?.value,
  () => {
    if (isReady?.value && mapData?.updateMarkers) {
      mapData.updateMarkers()
    }
  }
)
</script>

<style scoped>
.map-labels-layer {
  pointer-events: none;
}
</style>
