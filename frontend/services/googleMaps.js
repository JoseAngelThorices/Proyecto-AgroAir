// filepath: frontend/services/googleMaps.js

// API Key de Google Maps
const GOOGLE_MAPS_API_KEY = 'AIzaSyCa6zfszvRszIgNhTaigsWqVcI23rPxH6M'

// Estado global de Google Maps
let googleMapsLoaded = false
let googleMapsPromise = null

// Función para cargar Google Maps usando script tags directos
function loadGoogleMapsScript() {
  return new Promise((resolve, reject) => {
    // Verificar si ya hay un script de Google Maps
    if (document.querySelector('script[src*="maps.googleapis.com"]')) {
      
      resolve()
      return
    }

    const script = document.createElement('script')
    script.src = `https://maps.googleapis.com/maps/api/js?key=${GOOGLE_MAPS_API_KEY}&libraries=geometry,drawing,places&v=weekly&loading=async`
    script.async = true
    script.defer = true
    
    script.onload = () => {
      
      resolve()
    }
    
    script.onerror = (error) => {

      reject(error)
    }
    
    document.head.appendChild(script)
    
  })
}

// Función para cargar Google Maps
export async function loadGoogleMaps() {
  if (googleMapsLoaded && window.google?.maps) {
    return window.google
  }
  
  if (!googleMapsPromise) {
    
    
    googleMapsPromise = loadGoogleMapsScript().then(() => {
      // Esperar un momento para que Google Maps se inicialice completamente
      return new Promise((resolve) => {
        const checkGoogleMaps = () => {
          if (window.google && window.google.maps && window.google.maps.Map) {
            googleMapsLoaded = true

            // Patch Google Maps event helpers to prefer passive listeners for
            // touch/wheel/scroll-like DOM events when possible. This avoids the
            // browser warning about non-passive listeners originating inside the
            // Google Maps library. We keep a guard to patch only once.
            try {
              if (window.google && window.google.maps && window.google.maps.event && !window.__gmapsEventPatched) {
                const ev = window.google.maps.event
                const originalAddDomListener = ev.addDomListener
                const originalAddDomListenerOnce = ev.addDomListenerOnce

                ev.addDomListener = function (instance, eventName, handler, capture) {
                  try {
                    if (instance && typeof instance.addEventListener === 'function') {
                      const cap = typeof capture === 'boolean' ? capture : false
                      try {
                        instance.addEventListener(eventName, handler, { passive: true, capture: cap })
                        return { remove: () => instance.removeEventListener(eventName, handler, { capture: cap }) }
                      } catch (e) {
                        instance.addEventListener(eventName, handler, cap)
                        return { remove: () => instance.removeEventListener(eventName, handler, cap) }
                      }
                    }
                  } catch (e) {
                    // fall back to original
                  }
                  return originalAddDomListener.apply(this, arguments)
                }

                ev.addDomListenerOnce = function (instance, eventName, handler, capture) {
                  try {
                    if (instance && typeof instance.addEventListener === 'function') {
                      const cap = typeof capture === 'boolean' ? capture : false
                      const onceHandler = function (e) {
                        try { handler.call(this, e) } finally {
                          try { instance.removeEventListener(eventName, onceHandler, { capture: cap }) } catch (err) {
                            try { instance.removeEventListener(eventName, onceHandler, cap) } catch (err2) {}
                          }
                        }
                      }
                      try {
                        instance.addEventListener(eventName, onceHandler, { passive: true, capture: cap })
                        return { remove: () => instance.removeEventListener(eventName, onceHandler, { capture: cap }) }
                      } catch (e) {
                        instance.addEventListener(eventName, onceHandler, cap)
                        return { remove: () => instance.removeEventListener(eventName, onceHandler, cap) }
                      }
                    }
                  } catch (e) {
                    // fall back
                  }
                  return originalAddDomListenerOnce.apply(this, arguments)
                }

                window.__gmapsEventPatched = true
              }
            } catch (e) {
              // ignore patch errors
            }

            resolve(window.google)
          } else {
            
            setTimeout(checkGoogleMaps, 100)
          }
        }
        checkGoogleMaps()
      })
    }).catch(error => {

      googleMapsPromise = null // Reset para permitir reintentos
      throw error
    })
  }
  
  return googleMapsPromise
}

// Función para verificar si Google Maps está cargado
export function isGoogleMapsLoaded() {
  return googleMapsLoaded && typeof window !== 'undefined' && window.google && window.google.maps
}

// Función para obtener el objeto google.maps
export function getGoogleMaps() {
  if (isGoogleMapsLoaded()) {
    return window.google.maps
  }
  throw new Error('Google Maps no está cargado. Llama a loadGoogleMaps() primero.')
}

export default {
  loadGoogleMaps,
  isGoogleMapsLoaded,
  getGoogleMaps
}