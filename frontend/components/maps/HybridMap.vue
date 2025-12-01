<template>
  <div ref="mapContainer" class="hybrid-map-container">
    <!-- Google Maps -->
    <div v-if="useGoogleMaps" ref="googleMapContainer" class="google-map-container"></div>

    <!-- OpenStreetMap fallback -->
    <div v-else ref="leafletMapContainer" class="leaflet-map-container"></div>

    <!-- Loading indicator -->
    <div v-if="!isReady" class="map-loading">
      <div class="spinner"></div>
      <div class="loading-text">Cargando mapa...</div>
    </div>
  </div>
</template>

<script setup>
import { nextTick, onMounted, onUnmounted, provide, ref, watch } from 'vue'
import { loadGoogleMaps } from '../../services/googleMaps.js'

// Leaflet se cargará dinámicamente solo cuando se necesite (fallback)
let L = null

// ===== Props / Emits =====
const props = defineProps({
  center: { type: Object, default: () => ({ lat: 41, lng: -4 }) },
  zoom: { type: Number, default: 10 },
  options: { type: Object, default: () => ({}) },
  zones: { type: Array, default: () => [] },
  currentZoom: { type: Number, default: 10 },
  minZoomForLabels: { type: Number, default: 18 },
  showControl: { type: Boolean, default: true },
  zoneYesterdayVolumes: { type: Object, default: () => ({}) },
  forceLeaflet: { type: Boolean, default: false } // 🧪 Testing: forzar Leaflet
})
const emit = defineEmits(['map-ready', 'zone-click'])

// ===== Refs =====
const googleMapContainer = ref(null)
const leafletMapContainer = ref(null)
const map = ref(null)
const isReady = ref(false)
const useGoogleMaps = ref(true)

// Polígonos y marcadores
const polygonsByZone = ref(new Map())
const volumeMarkers = ref([])
const keyMarkers = ref([])

// Proveer instancia a hijos
provide('hybridMap', map)
provide('mapReady', isReady)

// ===== Inicialización Mapas =====
const initGoogleMap = async () => {
  try {
    if (props.forceLeaflet) {
      throw new Error('Force Leaflet mode enabled for testing')
    }

    if (!googleMapContainer.value) {
      throw new Error('Google Maps container not ready')
    }

    await loadGoogleMaps()
    if (!window.google?.maps) {
      throw new Error('Google Maps API not loaded')
    }

    const mapOptions = {
      center: props.center,
      zoom: props.zoom,
      mapTypeId: 'satellite',
      mapTypeControl: false,
      streetViewControl: false,
      fullscreenControl: false,
      zoomControl: false,  // Ocultar botones de zoom
      scaleControl: true,  // Mostrar escala
      rotateControl: false, // Ocultar rotación para mantener consistencia
      ...props.options
    }

    map.value = new window.google.maps.Map(googleMapContainer.value, mapOptions)

    map.value.addListener('zoom_changed', () => {
      updateMarkers()
    })

    updateZones()
    isReady.value = true
    emit('map-ready', map.value)
  } catch (err) {
    useGoogleMaps.value = false
    await nextTick()
    await new Promise(resolve => setTimeout(resolve, 100))
    await initLeafletMap()
  }
}

const initLeafletMap = async () => {
  try {
    if (!leafletMapContainer.value) {
      return
    }

    // Lazy load de Leaflet solo cuando se necesita
    if (!L) {
      const leafletModule = await import('leaflet')
      L = leafletModule.default
      await import('leaflet/dist/leaflet.css')
    }

    map.value = L.map(leafletMapContainer.value, {
      center: [props.center.lat, props.center.lng],
      zoom: props.zoom,
      ...props.options
    })

    // Usar Esri World Imagery (satelital gratuito y de alta calidad)
    // Alternativas si falla: Google Satellite (híbrido), Mapbox Satellite
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
      attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community',
      maxZoom: 19
    }).addTo(map.value)
    
    // Opcional: Agregar capa de etiquetas sobre el satélite para mejor orientación
    L.tileLayer('https://{s}.basemaps.cartocdn.com/light_only_labels/{z}/{x}/{y}{r}.png', {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
      subdomains: 'abcd',
      maxZoom: 20,
      opacity: 0.7 // Semi-transparente para no ocultar la imagen satelital
    }).addTo(map.value)

    map.value.on('zoomend', () => {
      updateMarkers()
    })

    updateZones()
    isReady.value = true
    emit('map-ready', map.value)
  } catch (err) {
    isReady.value = true
  }
}

// ===== Helpers =====
const getScaleFactor = () => {
  const z = map.value?.getZoom?.() ?? props.zoom
  return Math.max(0.6, Math.min(z / 7, 1))
}

const checkZoneCoordinates = (zone) =>
  zone.latitude1 && zone.longitude1 &&
  zone.latitude2 && zone.longitude2 &&
  zone.latitude3 && zone.longitude3 &&
  zone.latitude4 && zone.longitude4

const getZoneCenter = (zone) => {
  const latitudes = [zone.latitude1, zone.latitude2, zone.latitude3, zone.latitude4]
  const longitudes = [zone.longitude1, zone.longitude2, zone.longitude3, zone.longitude4]
  return {
    lat: latitudes.reduce((a, b) => a + b, 0) / latitudes.length,
    lng: longitudes.reduce((a, b) => a + b, 0) / longitudes.length
  }
}

const getZoneIrrigationPosition = (zone) => getZoneCenter(zone)

const getZoneLabelPosition = (zone) => {
  const lats = [zone.latitude1, zone.latitude2, zone.latitude3, zone.latitude4]
  const lngs = [zone.longitude1, zone.longitude2, zone.longitude3, zone.longitude4]
  const minLat = Math.min(...lats), maxLat = Math.max(...lats)
  const minLng = Math.min(...lngs), maxLng = Math.max(...lngs)
  const inset = 0.1
  return { lat: (minLat + maxLat) / 2, lng: maxLng - (maxLng - minLng) * inset }
}

const getBorderColor = (color) => {
  const map = {
    '#4caf50': '#2e7d32',
    '#ff0000': '#c62828',
    '#ff9800': '#e65100',
    '#ce93d8': '#8e24aa'
  }
  return map[color] || '#333333'
}

const getZoneIcon = (zone) => {
  const backgroundColor = '#808080'
  const borderColor = getBorderColor(backgroundColor)
  const zoneLabel = `🔑 ${String(zone.idMapa || zone.id)}`
  const height = 22, paddingX = 14, charW = 7, minWidth = 28
  const width = Math.max(minWidth, paddingX + zoneLabel.length * charW)
  const radius = Math.round(height / 2)
  const textY = Math.round(height * 0.7)
  const scale = getScaleFactor()
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">
    <rect width="${width}" height="${height}" rx="${radius}" fill="${backgroundColor}" stroke="${borderColor}" stroke-width="2"/>
    <text x="${width / 2}" y="${textY}" text-anchor="middle" fill="white"
      font-family="Arial, sans-serif" font-size="12" font-weight="bold">${zoneLabel}</text>
  </svg>`
  return {
    url: 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent(svg),
    scaledSize: useGoogleMaps.value ? { width: width * scale, height: height * scale } : [width * scale, height * scale],
    anchor: useGoogleMaps.value ? { x: width / 2, y: height / 2 } : [width / 2, height / 2]
  }
}

const getZoneIrrigationIcon = (zone) => {
  let volume = props.zoneYesterdayVolumes[zone.id]
  if (!Number.isFinite(volume)) volume = 0
  const volumeText = volume > 0 ? String(Math.round(volume)) : '0'
  const backgroundColor = zone.polygonColor || '#ce93d8'
  const borderColor = getBorderColor(backgroundColor)
  const textColor = '#ffffff'
  const height = 24, paddingX = 16, charW = 9, minWidth = 34
  const width = Math.max(minWidth, paddingX + volumeText.length * charW)
  const radius = Math.round(height / 2)
  const textY = Math.round(height * 0.75)
  const fontSize = height - 4
  const scale = getScaleFactor()
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">
    <rect width="${width}" height="${height}" rx="${radius}" fill="${backgroundColor}" stroke="${borderColor}" stroke-width="2"/>
    <text x="${width / 2}" y="${textY}" text-anchor="middle" fill="${textColor}"
      font-family="Arial, sans-serif" font-size="${fontSize}" font-weight="bold">${volumeText}</text>
  </svg>`
  return {
    url: 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent(svg),
    scaledSize: useGoogleMaps.value ? { width: width * scale, height: height * scale } : [width * scale, height * scale],
    anchor: useGoogleMaps.value ? { x: width / 2, y: height / 2 } : [width / 2, height / 2]
  }
}

// ===== Polígonos =====
const upsertZonePolygon = (zone) => {
  const id = zone.id
  const fillColor = zone.polygonColor || '#ce93d8'
  const strokeColor = fillColor
  const fillOpacity = 0.35
  const strokeOpacity = 0.6

  if (useGoogleMaps.value) {
    if (polygonsByZone.value.has(id)) {
      polygonsByZone.value.get(id).setOptions({ fillColor, strokeColor, fillOpacity, strokeOpacity })
      return
    }
    const paths = [
      { lat: zone.latitude1, lng: zone.longitude1 },
      { lat: zone.latitude2, lng: zone.longitude2 },
      { lat: zone.latitude3, lng: zone.longitude3 },
      { lat: zone.latitude4, lng: zone.longitude4 }
    ]
    const polygon = new window.google.maps.Polygon({
      paths, fillColor, strokeColor, fillOpacity, strokeOpacity, strokeWeight: 2
    })
    polygon.setMap(map.value)
    polygon.addListener('click', () => emit('zone-click', zone))
    polygonsByZone.value.set(id, polygon)
  } else {
    if (polygonsByZone.value.has(id)) {
      polygonsByZone.value.get(id).setStyle({ fillColor, color: strokeColor, fillOpacity, opacity: strokeOpacity })
      return
    }
    const coords = [
      [zone.latitude1, zone.longitude1],
      [zone.latitude2, zone.longitude2],
      [zone.latitude3, zone.longitude3],
      [zone.latitude4, zone.longitude4]
    ]
    const polygon = L.polygon(coords, {
      fillColor, color: strokeColor, fillOpacity, opacity: strokeOpacity, weight: 2
    }).addTo(map.value)
    polygon.on('click', () => emit('zone-click', zone))
    polygonsByZone.value.set(id, polygon)
  }
}

// ===== Helper para crear markers sin deprecation warning =====
// Google Maps muestra un warning por usar Marker en lugar de AdvancedMarkerElement,
// pero AdvancedMarkerElement no soporta iconos personalizados aún.
// Esta función suprime temporalmente el warning.
const createMarkerWithIcon = (options) => {
  const originalWarn = console.warn
  const originalError = console.error
  
  // Suprimir warnings de deprecation de Google Maps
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
  
  // Restaurar console
  console.warn = originalWarn
  console.error = originalError
  
  return marker
}

// ===== Marcadores =====
const addIrrigationMarker = (zone) => {
  const position = getZoneIrrigationPosition(zone)
  const icon = getZoneIrrigationIcon(zone)

  let marker
  if (useGoogleMaps.value) {
    // Usar helper que suprime el deprecation warning
    marker = createMarkerWithIcon({ position, map: map.value, icon })
  } else {
    // Solo crear leafletIcon si estamos usando Leaflet
    const leafletIcon = L.icon({ iconUrl: icon.url, iconSize: icon.scaledSize ?? [40, 24] })
    marker = L.marker([position.lat, position.lng], { icon: leafletIcon }).addTo(map.value)
  }

  marker.addListener?.('click', () => emit('zone-click', zone))
  marker.on?.('click', () => emit('zone-click', zone))
  try { marker.__zoneId = zone.id } catch {}
  volumeMarkers.value.push(marker)
}

const addZoneLabelMarker = (zone) => {
  const position = getZoneLabelPosition(zone)
  const icon = getZoneIcon(zone)

  let marker
  if (useGoogleMaps.value) {
    // Usar helper que suprime el deprecation warning
    marker = createMarkerWithIcon({ position, map: map.value, icon })
  } else {
    // Solo crear leafletIcon si estamos usando Leaflet
    const leafletIcon = L.icon({ iconUrl: icon.url, iconSize: icon.scaledSize ?? [40, 22] })
    marker = L.marker([position.lat, position.lng], { icon: leafletIcon }).addTo(map.value)
  }

  marker.addListener?.('click', () => emit('zone-click', zone))
  marker.on?.('click', () => emit('zone-click', zone))
  try { marker.__zoneId = zone.id } catch {}
  keyMarkers.value.push(marker)
}

// ===== Limpieza =====
const clearVolumeMarkers = () => {
  volumeMarkers.value.forEach(m => {
    try {
      if (useGoogleMaps.value) {
        m.setVisible?.(false)
        m.setMap?.(null)
        window.google?.maps?.event?.clearInstanceListeners?.(m)
      } else {
        if (map.value?.hasLayer?.(m)) map.value.removeLayer(m)
      }
    } catch (e) {
    }
  })
  volumeMarkers.value = []
}

const clearKeyMarkers = () => {
  keyMarkers.value.forEach(m => {
    try {
      if (useGoogleMaps.value) {
        m.setVisible?.(false)
        m.setMap?.(null)
        window.google?.maps?.event?.clearInstanceListeners?.(m)
      } else {
        if (map.value?.hasLayer?.(m)) map.value.removeLayer(m)
      }
    } catch (e) {
    }
  })
  keyMarkers.value = []
}

const clearMarkers = () => {
  clearVolumeMarkers()
  clearKeyMarkers()
}

// ===== Actualización de marcadores según zoom =====
const updateMarkers = () => {
  if (!map.value || !isReady.value) return
  const z = map.value?.getZoom?.() ?? props.zoom
  const threshold = Number(props.minZoomForLabels ?? 18)

  clearKeyMarkers()

  if (volumeMarkers.value.length === 0) {
    props.zones?.forEach(zone => {
      if (checkZoneCoordinates(zone)) addIrrigationMarker(zone)
    })
  }

  if (z >= threshold) {
    props.zones?.forEach(zone => {
      if (checkZoneCoordinates(zone)) addZoneLabelMarker(zone)
    })
  }
}

// ===== Actualización de zonas =====
const updateZones = () => {
  if (!map.value || !isReady.value) return

  if (!props.zones || props.zones.length === 0) {
    polygonsByZone.value.forEach(p => useGoogleMaps.value ? p.setMap(null) : map.value.removeLayer(p))
    polygonsByZone.value.clear()
    clearMarkers()
    return
  }

  const vivos = new Set(props.zones.map(z => z.id))
  props.zones.forEach(zone => {
    if (checkZoneCoordinates(zone)) upsertZonePolygon(zone)
  })

  polygonsByZone.value.forEach((poly, zoneId) => {
    if (!vivos.has(zoneId)) {
      if (useGoogleMaps.value) poly.setMap(null)
      else map.value.removeLayer(poly)
      polygonsByZone.value.delete(zoneId)
    }
  })

  clearMarkers()
  updateMarkers()
}

const updateCenter = (c) => {
  if (!map.value || !isReady.value || !c) return
  if (useGoogleMaps.value) map.value.setCenter(c)
  else map.value.setView([c.lat, c.lng], map.value.getZoom())
}

const updateZoom = (z) => {
  if (!map.value || !isReady.value || z == null) return
  if (useGoogleMaps.value) map.value.setZoom(z)
  else map.value.setZoom(z)
  updateMarkers()
}

// ===== Watchers =====
watch(() => props.center, updateCenter, { deep: true })
watch(() => props.zoom, updateZoom)
watch(() => props.zones, (newZones, oldZones) => {
  updateZones()
}, { deep: true })

// ===== Lifecycle =====
onMounted(() => nextTick(initGoogleMap))

onUnmounted(() => {
  polygonsByZone.value.forEach(p => {
    if (useGoogleMaps.value) p.setMap(null)
    else map.value.removeLayer(p)
  })
  polygonsByZone.value.clear()
  clearMarkers()
  if (map.value) {
    if (useGoogleMaps.value) window.google?.maps?.event?.clearInstanceListeners?.(map.value)
    else map.value.remove()
    map.value = null
  }
  isReady.value = false
})

// ===== Expose =====
defineExpose({
  map,
  isReady,
  getMap: () => map.value,
  useGoogleMaps,
  updateZones
})
</script>
