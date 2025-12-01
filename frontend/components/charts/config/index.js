// frontend/charts/config/index.js
/**
 * Factory de configuraciones - Exporta clases de configuración
 * ✅ Mantiene compatibilidad con código existente
 */

// Irrigation
export {
    BaseLinearBar, createIrrigationBar,
    IRRIGATION_BAR_THEME, Riego2Gauge,
    Riego3Gauge,
    Riego4Gauge, Riego4GaugeHidro,
    RiegoBar,
    RiegoBar2,
    RiegoBar3, RiegoGauge, RiegoGaugeHidro
} from './irrigationConfig.js'

// Nutrients
export {
    createNutrientBar, createNutrientGauge, Nutrientes2Bar, Nutrientes2Gauge, NutrientesBar, NutrientesGauge
} from './nutrientConfig.js'

// Soil
export {
    createSoilGauge,
    createSoilLine, SueloGauge,
    SueloLine
} from './soilConfig.js'

// Cultivation
export {
    createCultivationGauge,
    createCultivationLine, CultivoGauge,
    CultivoLine
} from './cultivationConfig.js'

// General (Histogram & Comparative)
export {
    Comparative, createComparative, createHistogram, Histogram
} from './generalConfig.js'

// Default Options
export {
    axisDefaults, barDefaults, defaultColors,
    defaultTooltip,
    gaugeDefaults, gridDefaults, lineDefaults
} from './defaultOptions.js'
