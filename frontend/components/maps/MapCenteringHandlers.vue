<template>
  <div class="map-centering-layer" />
</template>

<script setup>
import { inject, watch, nextTick } from 'vue'
import { getZoneCenter, checkZoneCoordinates } from '@/composables/maps/MapUtils.js'

const map = inject('map', null)
const isReady = inject('isReady', null)
const zones = inject('zones', [])

const fitBoundsToZones = () => {
  if (!isReady?.value || !map?.value || !window.google?.maps || !zones || zones.length === 0) {
    return
  }

  try {
    const bounds = new window.google.maps.LatLngBounds()

    zones.forEach((zone) => {
      if (!checkZoneCoordinates(zone)) return

      const latlngs = [
        new window.google.maps.LatLng(zone.latitude1, zone.longitude1),
        new window.google.maps.LatLng(zone.latitude2, zone.longitude2),
        new window.google.maps.LatLng(zone.latitude3, zone.longitude3),
        new window.google.maps.LatLng(zone.latitude4, zone.longitude4)
      ]

      latlngs.forEach((p) => bounds.extend(p))

      // forzar algo de área extra alrededor del centro
      const center = getZoneCenter(zone)
      const offset = 0.0008
      bounds.extend(
        new window.google.maps.LatLng(center.lat + offset, center.lng + offset)
      )
      bounds.extend(
        new window.google.maps.LatLng(center.lat - offset, center.lng - offset)
      )
    })

    const isMobile = window.innerWidth < 768
    const padding = isMobile
      ? { top: 40, right: 15, bottom: 280, left: 15 }
      : { top: 40, right: 60, bottom: 320, left: 60 }

    map.value.fitBounds(bounds, padding)
  } catch (e) {
    // silencioso: si falla no rompemos el mapa
  }
}

watch(
  () => isReady?.value,
  (ready) => {
    if (ready) {
      nextTick(() => fitBoundsToZones())
    }
  },
  { immediate: true }
)

watch(
  () => zones,
  () => {
    if (isReady?.value) {
      nextTick(() => fitBoundsToZones())
    }
  },
  { deep: true }
)
</script>

<style scoped>
.map-centering-layer {
  pointer-events: none;
}
</style>
