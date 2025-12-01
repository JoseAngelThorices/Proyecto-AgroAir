// frontend/composables/maps/useFarmlandMapData.js
import { ref, watch } from 'vue'
import {
  getZoneCenter,
  getZoneLabelPosition,
  getZoneIcon,
  getZoneIrrigationIcon,
  checkZoneCoordinates
} from '@/composables/maps/MapUtils.js'

export function useFarmlandMapData (props, ui, emit) {
  const polygonsByZone = ref(new Map())
  const volumeMarkers = ref([])
  const keyMarkers = ref([])

  const getScaleFactor = () => {
    const z =
      (ui.map.value && ui.map.value.getZoom && ui.map.value.getZoom()) ||
      props.zoom ||
      10
    return Math.max(0.6, Math.min(z / 7, 1))
  }

  /**
   * Helper para crear markers de Google sin mostrar el warning de deprecación.
   */
  const createMarkerWithIcon = (options) => {
    if (!window.google?.maps?.Marker) return null

    const originalWarn = console.warn
    const originalError = console.error

    console.warn = (...args) => {
      const msg = args[0]?.toString() || ''
      if (!msg.includes('google.maps.Marker is deprecated')) {
        originalWarn.apply(console, args)
      }
    }
    console.error = (...args) => {
      const msg = args[0]?.toString() || ''
      if (!msg.includes('google.maps.Marker is deprecated')) {
        originalError.apply(console, args)
      }
    }

    const marker = new window.google.maps.Marker(options)

    console.warn = originalWarn
    console.error = originalError

    return marker
  }

  // ================= POLÍGONOS =================
  const upsertZonePolygon = (zone) => {
    if (!ui.map.value || !checkZoneCoordinates(zone)) return

    const id = zone.id
    const fillColor = zone.polygonColor || '#ce93d8'
    const strokeColor = fillColor
    const fillOpacity = 0.35
    const strokeOpacity = 0.6

    if (ui.useGoogleMaps.value) {
      if (polygonsByZone.value.has(id)) {
        polygonsByZone.value
          .get(id)
          .setOptions({ fillColor, strokeColor, fillOpacity, strokeOpacity })
        return
      }

      const paths = [
        { lat: zone.latitude1, lng: zone.longitude1 },
        { lat: zone.latitude2, lng: zone.longitude2 },
        { lat: zone.latitude3, lng: zone.longitude3 },
        { lat: zone.latitude4, lng: zone.longitude4 }
      ]

      const polygon = new window.google.maps.Polygon({
        paths,
        fillColor,
        strokeColor,
        fillOpacity,
        strokeOpacity,
        strokeWeight: 2
      })

      polygon.setMap(ui.map.value)
      polygon.addListener('click', () => emit?.('zone-click', zone))
      polygonsByZone.value.set(id, polygon)
    } else {
      // Leaflet
      if (!window.L && !(window.leaflet || window.L)) {
        // la referencia real a L la maneja useFarmlandMapUI internamente;
        // aquí asumimos que existe globalmente si se está usando Leaflet.
      }
      const L = window.L || window.leaflet
      if (!L) return

      if (polygonsByZone.value.has(id)) {
        polygonsByZone.value
          .get(id)
          .setStyle({
            fillColor,
            color: strokeColor,
            fillOpacity,
            opacity: strokeOpacity
          })
        return
      }

      const coords = [
        [zone.latitude1, zone.longitude1],
        [zone.latitude2, zone.longitude2],
        [zone.latitude3, zone.longitude3],
        [zone.latitude4, zone.longitude4]
      ]

      const polygon = L.polygon(coords, {
        fillColor,
        color: strokeColor,
        fillOpacity,
        opacity: strokeOpacity,
        weight: 2
      }).addTo(ui.map.value)

      polygon.on('click', () => emit?.('zone-click', zone))
      polygonsByZone.value.set(id, polygon)
    }
  }

  const clearPolygons = () => {
    polygonsByZone.value.forEach((poly) => {
      try {
        if (ui.useGoogleMaps.value) {
          poly.setMap(null)
        } else if (ui.map.value?.removeLayer) {
          ui.map.value.removeLayer(poly)
        }
      } catch (_) {}
    })
    polygonsByZone.value.clear()
  }

  // ================= MARCADORES =================
  const clearVolumeMarkers = () => {
    volumeMarkers.value.forEach((m) => {
      try {
        if (ui.useGoogleMaps.value) {
          m.setVisible?.(false)
          m.setMap?.(null)
          window.google?.maps?.event?.clearInstanceListeners?.(m)
        } else if (ui.map.value?.hasLayer?.(m)) {
          ui.map.value.removeLayer(m)
        }
      } catch (_) {}
    })
    volumeMarkers.value = []
  }

  const clearKeyMarkers = () => {
    keyMarkers.value.forEach((m) => {
      try {
        if (ui.useGoogleMaps.value) {
          m.setVisible?.(false)
          m.setMap?.(null)
          window.google?.maps?.event?.clearInstanceListeners?.(m)
        } else if (ui.map.value?.hasLayer?.(m)) {
          ui.map.value.removeLayer(m)
        }
      } catch (_) {}
    })
    keyMarkers.value = []
  }

  const clearMarkers = () => {
    clearVolumeMarkers()
    clearKeyMarkers()
  }

  const addIrrigationMarker = (zone) => {
    if (!ui.map.value || !checkZoneCoordinates(zone)) return

    const position = getZoneCenter(zone)
    const icon = getZoneIrrigationIcon(zone, props.zoneYesterdayVolumes, getScaleFactor)

    let marker

    if (ui.useGoogleMaps.value) {
      marker = createMarkerWithIcon({
        position,
        map: ui.map.value,
        icon
      })
    } else {
      const L = window.L || window.leaflet
      if (!L) return

      const leafletIcon = L.icon({
        iconUrl: icon.url,
        iconSize: icon.scaledSize ?? [40, 24]
      })

      marker = L.marker([position.lat, position.lng], {
        icon: leafletIcon
      }).addTo(ui.map.value)
    }

    // Eventos de click (Google / Leaflet)
    marker?.addListener?.('click', () => emit?.('zone-click', zone))
    marker?.on?.('click', () => emit?.('zone-click', zone))

    try {
      marker.__zoneId = zone.id
    } catch (_) {}

    volumeMarkers.value.push(marker)
  }

  const addZoneLabelMarker = (zone) => {
    if (!ui.map.value || !checkZoneCoordinates(zone)) return

    const position = getZoneLabelPosition(zone)
    const icon = getZoneIcon(zone, getScaleFactor)

    let marker

    if (ui.useGoogleMaps.value) {
      marker = createMarkerWithIcon({
        position,
        map: ui.map.value,
        icon
      })
    } else {
      const L = window.L || window.leaflet
      if (!L) return

      const leafletIcon = L.icon({
        iconUrl: icon.url,
        iconSize: icon.scaledSize ?? [40, 22]
      })

      marker = L.marker([position.lat, position.lng], {
        icon: leafletIcon
      }).addTo(ui.map.value)
    }

    marker?.addListener?.('click', () => emit?.('zone-click', zone))
    marker?.on?.('click', () => emit?.('zone-click', zone))

    try {
      marker.__zoneId = zone.id
    } catch (_) {}

    keyMarkers.value.push(marker)
  }

  const updateMarkers = () => {
    if (!ui.map.value || !ui.isReady.value) return

    const z =
      (ui.map.value.getZoom && ui.map.value.getZoom()) || props.zoom || 10
    const threshold = Number(props.minZoomForLabels ?? 18)

    clearKeyMarkers()

    // Volúmenes (si no existen)
    if (volumeMarkers.value.length === 0) {
      props.zones?.forEach((zone) => {
        if (checkZoneCoordinates(zone)) {
          addIrrigationMarker(zone)
        }
      })
    }

    // Labels solo si el zoom >= threshold
    if (z >= threshold) {
      props.zones?.forEach((zone) => {
        if (checkZoneCoordinates(zone)) {
          addZoneLabelMarker(zone)
        }
      })
    }
  }

  // ================= ZONAS =================
  const updateZones = () => {
    if (!ui.map.value || !ui.isReady.value) return

    if (!props.zones || props.zones.length === 0) {
      clearPolygons()
      clearMarkers()
      return
    }

    const vivos = new Set(props.zones.map((z) => z.id))

    props.zones.forEach((zone) => {
      if (checkZoneCoordinates(zone)) {
        upsertZonePolygon(zone)
      }
    })

    polygonsByZone.value.forEach((poly, zoneId) => {
      if (!vivos.has(zoneId)) {
        try {
          if (ui.useGoogleMaps.value) {
            poly.setMap(null)
          } else if (ui.map.value?.removeLayer) {
            ui.map.value.removeLayer(poly)
          }
        } catch (_) {}
        polygonsByZone.value.delete(zoneId)
      }
    })

    clearMarkers()
    updateMarkers()
  }

  // ===== Watchers =====
  watch(
    () => ui.isReady.value,
    (ready) => {
      if (ready) {
        updateZones()
      }
    },
    { immediate: true }
  )

  watch(
    () => props.zones,
    () => {
      updateZones()
    },
    { deep: true }
  )

  watch(
    () => props.zoneYesterdayVolumes,
    () => {
      // los volúmenes cambian => refrescar marcadores
      clearVolumeMarkers()
      updateMarkers()
    },
    { deep: true }
  )

  watch(
    () => ui.currentZoom.value,
    () => {
      // Zoom cambia => recalcular labels
      updateMarkers()
    }
  )

  return {
    polygonsByZone,
    volumeMarkers,
    keyMarkers,
    updateZones,
    updateMarkers,
    clearMarkers,
    clearPolygons
  }
}
