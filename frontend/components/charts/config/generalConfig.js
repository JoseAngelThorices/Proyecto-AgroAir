/**
 * Chart Configuration - Módulo principal
 * 
 * Este archivo actúa como punto de entrada para todas las configuraciones de charts.
 * La implementación real está organizada en módulos específicos:
 * 
 * - ../utils/colorHelpers.js - Utilidades para manipulación de colores
 * - ../utils/chartHelpers.js - Utilidades generales para charts
 * - builders/comparativeOptions.js - Funciones puras para crear opciones de charts comparativos
 * - builders/histogramOptions.js - Funciones puras para crear opciones de histogramas
 * - classes/Comparative.js - Clase factory para charts comparativos complejos
 * - classes/Histogram.js - Clase factory para histogramas/time-series complejos
 * 
 * @module charts/config/generalConfig
 */

// Re-exportar funciones builder desde builders/
export { createComparative } from './builders/comparativeOptions'
export { createHistogram } from './builders/histogramOptions'

// Re-exportar clases desde classes/
export { Comparative, Histogram } from './classes'

// Re-exportar utilidades para backwards compatibility
export {
  generateAlternatingColors, toGradientStops
} from '../utils/colorHelpers'

export {
  extractHumidityZones,
  getDateRange, getMaxValue, getMinValue, isComparisonMode, removeDuplicates
} from '../utils/chartHelpers'

