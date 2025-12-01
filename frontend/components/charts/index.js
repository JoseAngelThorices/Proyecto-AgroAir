// frontend/components/charts/index.js
/**
 * Main charts barrel export
 * Re-exports all chart configurations and classes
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
} from './config/irrigationConfig.js'

// Nutrients
export {
    createNutrientBar, createNutrientGauge, Nutrientes2Bar, Nutrientes2Gauge, NutrientesBar, NutrientesGauge
} from './config/nutrientConfig.js'

// Soil
export {
    createSoilGauge,
    createSoilLine, SueloGauge,
    SueloLine
} from './config/soilConfig.js'

// Cultivation
export {
    createCultivationGauge,
    createCultivationLine, CultivoGauge,
    CultivoLine
} from './config/cultivationConfig.js'

// General (Histogram & Comparative)
export {
    Comparative, createComparative, createHistogram, Histogram
} from './config/generalConfig.js'

// Default Options
export {
    axisDefaults, barDefaults, defaultColors,
    defaultTooltip,
    gaugeDefaults, gridDefaults, lineDefaults
} from './config/defaultOptions.js'
