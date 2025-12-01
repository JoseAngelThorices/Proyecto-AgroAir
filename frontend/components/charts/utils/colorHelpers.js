/**
 * Utilidades puras para manejo de colores en gráficos
 * @module charts/utils/colorHelpers
 */

/**
 * Convierte stops de gradiente del formato {upTo, color} al formato ECharts
 * @param {Array<{upTo: number, color: string}>} stops - Stops en formato personalizado
 * @returns {Array<{offset: number, color: string}>} Stops en formato ECharts
 * 
 * @example
 * toGradientStops([
 *   { upTo: 50, color: '#ff0000' },
 *   { upTo: 100, color: '#00ff00' }
 * ])
 * // => [
 * //   { offset: 0, color: '#ff0000' },
 * //   { offset: 0.5, color: '#ff0000' },
 * //   { offset: 1, color: '#00ff00' }
 * // ]
 */
export function toGradientStops(stops) {
  const out = (stops || []).map(function (s) {
    return {
      offset: Math.min(1, Math.max(0, s.upTo / 100)),
      color: s.color
    }
  })
  
  // Si no hay stops, retornar gris por defecto
  if (!out.length) {
    return [
      { offset: 0, color: '#E0E0E0' },
      { offset: 1, color: '#E0E0E0' }
    ]
  }
  
  // Asegurar que haya un stop en 0 y uno en 1
  if (out[0].offset > 0) {
    out.unshift({ offset: 0, color: out[0].color })
  }
  if (out[out.length - 1].offset < 1) {
    out.push({ offset: 1, color: out[out.length - 1].color })
  }
  
  return out
}

/**
 * Genera tonos claro y oscuro basados en un color hexadecimal
 * Útil para crear variantes de un mismo color en modo comparación
 * 
 * @param {string} hexColor - Color en formato hexadecimal (#RRGGBB)
 * @returns {{lightColor: string, darkColor: string}} Colores claro y oscuro
 * 
 * @example
 * generateAlternatingColors('#3b82f6')
 * // => { lightColor: '#6b9ef7', darkColor: '#2f68c4' }
 */
export function generateAlternatingColors(hexColor) {
  // Convertir hex a RGB
  const hex = hexColor.replace('#', '')
  const r = parseInt(hex.substring(0, 2), 16)
  const g = parseInt(hex.substring(2, 4), 16)
  const b = parseInt(hex.substring(4, 6), 16)
  
  // Generar tono claro (aumentar brillo ~30%)
  const lightR = Math.min(255, Math.round(r + (255 - r) * 0.3))
  const lightG = Math.min(255, Math.round(g + (255 - g) * 0.3))
  const lightB = Math.min(255, Math.round(b + (255 - b) * 0.3))
  const lightColor = `#${lightR.toString(16).padStart(2, '0')}${lightG.toString(16).padStart(2, '0')}${lightB.toString(16).padStart(2, '0')}`
  
  // Generar tono oscuro (reducir brillo ~20%)
  const darkR = Math.round(r * 0.8)
  const darkG = Math.round(g * 0.8)
  const darkB = Math.round(b * 0.8)
  const darkColor = `#${darkR.toString(16).padStart(2, '0')}${darkG.toString(16).padStart(2, '0')}${darkB.toString(16).padStart(2, '0')}`
  
  return { lightColor, darkColor }
}

/**
 * Crea una paleta de colores con transparencia variable
 * @param {string} baseColor - Color base en formato hexadecimal
 * @param {number} count - Número de variantes a generar
 * @returns {Array<string>} Array de colores con diferentes opacidades
 */
export function createColorVariants(baseColor, count) {
  const variants = []
  for (let i = 0; i < count; i++) {
    const opacity = 1 - (i * 0.15) // Reducir opacidad gradualmente
    variants.push(`${baseColor}${Math.round(opacity * 255).toString(16).padStart(2, '0')}`)
  }
  return variants
}
