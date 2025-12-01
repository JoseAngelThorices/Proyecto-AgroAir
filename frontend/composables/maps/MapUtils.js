// Función para calcular el centro de una zona
export function getZoneCenter(zone) {
  return {
    lat:
      (zone.latitude1 +
        zone.latitude2 +
        zone.latitude3 +
        zone.latitude4) /
      4,
    lng:
      (zone.longitude1 +
        zone.longitude2 +
        zone.longitude3 +
        zone.longitude4) /
      4
  }
}

// Verifica si las coordenadas son válidas
export function checkZoneCoordinates(zone) {
  return (
    zone.latitude1 &&
    zone.latitude2 &&
    zone.latitude3 &&
    zone.latitude4 &&
    zone.longitude1 &&
    zone.longitude2 &&
    zone.longitude3 &&
    zone.longitude4
  )
}

// Obtiene el icono de una zona
export function getZoneIrrigationIcon(zone) {
  if (zone.has_alerts) return 'alert'
  if (zone.is_irrigating) return 'irrigating'
  return 'normal'
}
