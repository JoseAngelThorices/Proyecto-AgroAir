// frontend/composables/maps/useFarmlandMapUI.js
import { ref, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { loadGoogleMaps } from '@/services/googleMaps'

let L = null // Leaflet singleton (lazy load)

export function useFarmlandMapUI (props, emit) {
  const googleMapContainer = ref(null)
  const leafletMapContainer = ref(null)
  const map = ref(null)
  const isReady = ref(false)
  const useGoogleMaps = ref(true)
  const currentZoom = ref(props.zoom ?? 10)

  /**
   * Inicializa el mapa principal respetando forceLeaflet
   */
  const initMap = async () => {
    if (map.value) return

    if (props.forceLeaflet) {
      useGoogleMaps.value = false
      await nextTick()
      await initLeafletMap()
    } else {
      await initGoogleMapOrFallback()
    }
  }

  const initGoogleMapOrFallback = async () => {
    try {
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
        zoomControl: false,
        scaleControl: true,
        rotateControl: false,
        ...props.options
      }

      map.value = new window.google.maps.Map(googleMapContainer.value, mapOptions)

      currentZoom.value = map.value.getZoom()

      map.value.addListener('zoom_changed', () => {
        currentZoom.value = map.value.getZoom()
      })

      isReady.value = true
      emit?.('map-ready', map.value)
    } catch (err) {
      // Fallback a Leaflet
      useGoogleMaps.value = false
      await nextTick()
      await new Promise(resolve => setTimeout(resolve, 80))
      await initLeafletMap()
    }
  }

  const initLeafletMap = async () => {
    if (!leafletMapContainer.value) return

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

    // Capa satélite (Esri)
    L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
      {
        attribution:
          'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community',
        maxZoom: 19
      }
    ).addTo(map.value)

    // Capa de etiquetas opcional
    L.tileLayer(
      'https://{s}.basemaps.cartocdn.com/light_only_labels/{z}/{x}/{y}{r}.png',
      {
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 20,
        opacity: 0.7
      }
    ).addTo(map.value)

    map.value.on('zoomend', () => {
      currentZoom.value = map.value.getZoom()
    })

    isReady.value = true
    emit?.('map-ready', map.value)
  }

  const updateCenter = (center) => {
    if (!map.value || !isReady.value || !center) return

    if (useGoogleMaps.value) {
      map.value.setCenter(center)
    } else if (L) {
      map.value.setView([center.lat, center.lng], map.value.getZoom())
    }
  }

  const updateZoom = (zoom) => {
    if (!map.value || !isReady.value || zoom == null) return

    if (useGoogleMaps.value) {
      map.value.setZoom(zoom)
    } else if (L) {
      map.value.setZoom(zoom)
    }
    currentZoom.value = zoom
  }

  // ===== Ciclo de vida =====
  onMounted(() => {
    nextTick(initMap)
  })

  onUnmounted(() => {
    if (map.value) {
      try {
        if (useGoogleMaps.value) {
          window.google?.maps?.event?.clearInstanceListeners?.(map.value)
        } else if (L) {
          map.value.remove()
        }
      } catch (_) {}
    }
    map.value = null
    isReady.value = false
  })

  // ===== Watchers de props center/zoom =====
  watch(
    () => props.center,
    (c) => updateCenter(c),
    { deep: true }
  )

  watch(
    () => props.zoom,
    (z) => updateZoom(z)
  )

  return {
    googleMapContainer,
    leafletMapContainer,
    map,
    isReady,
    useGoogleMaps,
    currentZoom,
    initMap,
    updateCenter,
    updateZoom
  }
}
