<template>
  <!-- No renderiza nada visual directamente, solo coordina la lógica -->
  <div class="map-polygons-layer" />
</template>

<script setup>
import { inject, watch } from 'vue'

const map = inject('map', null)
const isReady = inject('isReady', null)
const mapData = inject('mapData', null)
const zones = inject('zones', [])

watch(
  () => isReady?.value,
  (ready) => {
    if (ready && mapData?.updateZones) {
      mapData.updateZones()
    }
  },
  { immediate: true }
)

watch(
  () => zones,
  () => {
    if (isReady?.value && mapData?.updateZones) {
      mapData.updateZones()
    }
  },
  { deep: true }
)
</script>

<style scoped>
.map-polygons-layer {
  pointer-events: none;
}
</style>
