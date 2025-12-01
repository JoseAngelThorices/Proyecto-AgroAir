// Indicator-related constants

// Indicator types
export const INDICATOR_TYPES = {
  // Productivity indicators
  YIELD: 'yield',
  PRODUCTIVITY_INDEX: 'productivity_index',
  HARVEST_EFFICIENCY: 'harvest_efficiency',

  // Water management indicators
  WATER_USE_EFFICIENCY: 'water_use_efficiency',
  IRRIGATION_EFFICIENCY: 'irrigation_efficiency',
  WATER_STRESS_INDEX: 'water_stress_index',
  SOIL_WATER_DEFICIT: 'soil_water_deficit',

  // Soil health indicators
  SOIL_HEALTH_INDEX: 'soil_health_index',
  ORGANIC_MATTER: 'organic_matter',
  SOIL_EROSION_RISK: 'soil_erosion_risk',
  SOIL_COMPACTION: 'soil_compaction',

  // Climate indicators
  HEAT_STRESS_DAYS: 'heat_stress_days',
  FROST_DAYS: 'frost_days',
  DROUGHT_INDEX: 'drought_index',
  CLIMATE_RESILIENCE: 'climate_resilience',

  // Economic indicators
  PROFIT_MARGIN: 'profit_margin',
  COST_EFFICIENCY: 'cost_efficiency',
  RETURN_ON_INVESTMENT: 'return_on_investment',
  BREAK_EVEN_POINT: 'break_even_point',

  // Environmental indicators
  CARBON_FOOTPRINT: 'carbon_footprint',
  WATER_FOOTPRINT: 'water_footprint',
  BIODIVERSITY_INDEX: 'biodiversity_index',
  SUSTAINABILITY_SCORE: 'sustainability_score',

  // Quality indicators
  CROP_QUALITY_INDEX: 'crop_quality_index',
  NUTRITIONAL_VALUE: 'nutritional_value',
  PEST_RESISTANCE: 'pest_resistance',
  DISEASE_RESISTANCE: 'disease_resistance'
}

// Indicator categories
export const INDICATOR_CATEGORIES = {
  PRODUCTIVITY: 'productivity',
  WATER_MANAGEMENT: 'water_management',
  SOIL_HEALTH: 'soil_health',
  CLIMATE: 'climate',
  ECONOMIC: 'economic',
  ENVIRONMENTAL: 'environmental',
  QUALITY: 'quality'
}

// Indicator category mappings
export const INDICATOR_CATEGORY_MAPPING = {
  [INDICATOR_TYPES.YIELD]: INDICATOR_CATEGORIES.PRODUCTIVITY,
  [INDICATOR_TYPES.PRODUCTIVITY_INDEX]: INDICATOR_CATEGORIES.PRODUCTIVITY,
  [INDICATOR_TYPES.HARVEST_EFFICIENCY]: INDICATOR_CATEGORIES.PRODUCTIVITY,

  [INDICATOR_TYPES.WATER_USE_EFFICIENCY]: INDICATOR_CATEGORIES.WATER_MANAGEMENT,
  [INDICATOR_TYPES.IRRIGATION_EFFICIENCY]: INDICATOR_CATEGORIES.WATER_MANAGEMENT,
  [INDICATOR_TYPES.WATER_STRESS_INDEX]: INDICATOR_CATEGORIES.WATER_MANAGEMENT,
  [INDICATOR_TYPES.SOIL_WATER_DEFICIT]: INDICATOR_CATEGORIES.WATER_MANAGEMENT,

  [INDICATOR_TYPES.SOIL_HEALTH_INDEX]: INDICATOR_CATEGORIES.SOIL_HEALTH,
  [INDICATOR_TYPES.ORGANIC_MATTER]: INDICATOR_CATEGORIES.SOIL_HEALTH,
  [INDICATOR_TYPES.SOIL_EROSION_RISK]: INDICATOR_CATEGORIES.SOIL_HEALTH,
  [INDICATOR_TYPES.SOIL_COMPACTION]: INDICATOR_CATEGORIES.SOIL_HEALTH,

  [INDICATOR_TYPES.HEAT_STRESS_DAYS]: INDICATOR_CATEGORIES.CLIMATE,
  [INDICATOR_TYPES.FROST_DAYS]: INDICATOR_CATEGORIES.CLIMATE,
  [INDICATOR_TYPES.DROUGHT_INDEX]: INDICATOR_CATEGORIES.CLIMATE,
  [INDICATOR_TYPES.CLIMATE_RESILIENCE]: INDICATOR_CATEGORIES.CLIMATE,

  [INDICATOR_TYPES.PROFIT_MARGIN]: INDICATOR_CATEGORIES.ECONOMIC,
  [INDICATOR_TYPES.COST_EFFICIENCY]: INDICATOR_CATEGORIES.ECONOMIC,
  [INDICATOR_TYPES.RETURN_ON_INVESTMENT]: INDICATOR_CATEGORIES.ECONOMIC,
  [INDICATOR_TYPES.BREAK_EVEN_POINT]: INDICATOR_CATEGORIES.ECONOMIC,

  [INDICATOR_TYPES.CARBON_FOOTPRINT]: INDICATOR_CATEGORIES.ENVIRONMENTAL,
  [INDICATOR_TYPES.WATER_FOOTPRINT]: INDICATOR_CATEGORIES.ENVIRONMENTAL,
  [INDICATOR_TYPES.BIODIVERSITY_INDEX]: INDICATOR_CATEGORIES.ENVIRONMENTAL,
  [INDICATOR_TYPES.SUSTAINABILITY_SCORE]: INDICATOR_CATEGORIES.ENVIRONMENTAL,

  [INDICATOR_TYPES.CROP_QUALITY_INDEX]: INDICATOR_CATEGORIES.QUALITY,
  [INDICATOR_TYPES.NUTRITIONAL_VALUE]: INDICATOR_CATEGORIES.QUALITY,
  [INDICATOR_TYPES.PEST_RESISTANCE]: INDICATOR_CATEGORIES.QUALITY,
  [INDICATOR_TYPES.DISEASE_RESISTANCE]: INDICATOR_CATEGORIES.QUALITY
}

// Indicator units
export const INDICATOR_UNITS = {
  [INDICATOR_TYPES.YIELD]: 'kg/ha',
  [INDICATOR_TYPES.PRODUCTIVITY_INDEX]: 'index',
  [INDICATOR_TYPES.HARVEST_EFFICIENCY]: '%',

  [INDICATOR_TYPES.WATER_USE_EFFICIENCY]: 'kg/m³',
  [INDICATOR_TYPES.IRRIGATION_EFFICIENCY]: '%',
  [INDICATOR_TYPES.WATER_STRESS_INDEX]: 'index',
  [INDICATOR_TYPES.SOIL_WATER_DEFICIT]: 'mm',

  [INDICATOR_TYPES.SOIL_HEALTH_INDEX]: 'index',
  [INDICATOR_TYPES.ORGANIC_MATTER]: '%',
  [INDICATOR_TYPES.SOIL_EROSION_RISK]: 'index',
  [INDICATOR_TYPES.SOIL_COMPACTION]: 'index',

  [INDICATOR_TYPES.HEAT_STRESS_DAYS]: 'days',
  [INDICATOR_TYPES.FROST_DAYS]: 'days',
  [INDICATOR_TYPES.DROUGHT_INDEX]: 'index',
  [INDICATOR_TYPES.CLIMATE_RESILIENCE]: 'index',

  [INDICATOR_TYPES.PROFIT_MARGIN]: '%',
  [INDICATOR_TYPES.COST_EFFICIENCY]: '€/kg',
  [INDICATOR_TYPES.RETURN_ON_INVESTMENT]: '%',
  [INDICATOR_TYPES.BREAK_EVEN_POINT]: '€',

  [INDICATOR_TYPES.CARBON_FOOTPRINT]: 'kg CO₂/ha',
  [INDICATOR_TYPES.WATER_FOOTPRINT]: 'm³/ha',
  [INDICATOR_TYPES.BIODIVERSITY_INDEX]: 'index',
  [INDICATOR_TYPES.SUSTAINABILITY_SCORE]: 'points',

  [INDICATOR_TYPES.CROP_QUALITY_INDEX]: 'index',
  [INDICATOR_TYPES.NUTRITIONAL_VALUE]: 'index',
  [INDICATOR_TYPES.PEST_RESISTANCE]: 'index',
  [INDICATOR_TYPES.DISEASE_RESISTANCE]: 'index'
}

// Indicator value ranges
export const INDICATOR_RANGES = {
  [INDICATOR_TYPES.YIELD]: { min: 0, max: 10000, optimal: { min: 2000, max: 8000 } },
  [INDICATOR_TYPES.PRODUCTIVITY_INDEX]: { min: 0, max: 100, optimal: { min: 70, max: 100 } },
  [INDICATOR_TYPES.HARVEST_EFFICIENCY]: { min: 0, max: 100, optimal: { min: 80, max: 95 } },

  [INDICATOR_TYPES.WATER_USE_EFFICIENCY]: { min: 0, max: 50, optimal: { min: 5, max: 20 } },
  [INDICATOR_TYPES.IRRIGATION_EFFICIENCY]: { min: 0, max: 100, optimal: { min: 70, max: 90 } },
  [INDICATOR_TYPES.WATER_STRESS_INDEX]: { min: 0, max: 1, optimal: { min: 0, max: 0.3 } },
  [INDICATOR_TYPES.SOIL_WATER_DEFICIT]: { min: 0, max: 200, optimal: { min: 0, max: 50 } },

  [INDICATOR_TYPES.SOIL_HEALTH_INDEX]: { min: 0, max: 100, optimal: { min: 60, max: 100 } },
  [INDICATOR_TYPES.ORGANIC_MATTER]: { min: 0, max: 20, optimal: { min: 2, max: 8 } },
  [INDICATOR_TYPES.SOIL_EROSION_RISK]: { min: 0, max: 100, optimal: { min: 0, max: 30 } },
  [INDICATOR_TYPES.SOIL_COMPACTION]: { min: 0, max: 100, optimal: { min: 0, max: 40 } },

  [INDICATOR_TYPES.HEAT_STRESS_DAYS]: { min: 0, max: 365, optimal: { min: 0, max: 10 } },
  [INDICATOR_TYPES.FROST_DAYS]: { min: 0, max: 365, optimal: { min: 0, max: 5 } },
  [INDICATOR_TYPES.DROUGHT_INDEX]: { min: 0, max: 5, optimal: { min: 0, max: 2 } },
  [INDICATOR_TYPES.CLIMATE_RESILIENCE]: { min: 0, max: 100, optimal: { min: 70, max: 100 } },

  [INDICATOR_TYPES.PROFIT_MARGIN]: { min: -100, max: 100, optimal: { min: 10, max: 50 } },
  [INDICATOR_TYPES.COST_EFFICIENCY]: { min: 0, max: 10, optimal: { min: 0.1, max: 2 } },
  [INDICATOR_TYPES.RETURN_ON_INVESTMENT]: { min: -100, max: 500, optimal: { min: 10, max: 100 } },
  [INDICATOR_TYPES.BREAK_EVEN_POINT]: { min: 0, max: 100000, optimal: null },

  [INDICATOR_TYPES.CARBON_FOOTPRINT]: { min: 0, max: 10000, optimal: { min: 0, max: 2000 } },
  [INDICATOR_TYPES.WATER_FOOTPRINT]: { min: 0, max: 10000, optimal: { min: 0, max: 2000 } },
  [INDICATOR_TYPES.BIODIVERSITY_INDEX]: { min: 0, max: 100, optimal: { min: 50, max: 100 } },
  [INDICATOR_TYPES.SUSTAINABILITY_SCORE]: { min: 0, max: 100, optimal: { min: 70, max: 100 } },

  [INDICATOR_TYPES.CROP_QUALITY_INDEX]: { min: 0, max: 100, optimal: { min: 70, max: 100 } },
  [INDICATOR_TYPES.NUTRITIONAL_VALUE]: { min: 0, max: 100, optimal: { min: 60, max: 100 } },
  [INDICATOR_TYPES.PEST_RESISTANCE]: { min: 0, max: 100, optimal: { min: 70, max: 100 } },
  [INDICATOR_TYPES.DISEASE_RESISTANCE]: { min: 0, max: 100, optimal: { min: 70, max: 100 } }
}

// Indicator status
export const INDICATOR_STATUS = {
  EXCELLENT: 'excellent',
  GOOD: 'good',
  FAIR: 'fair',
  POOR: 'poor',
  CRITICAL: 'critical'
}

// Indicator calculation periods
export const INDICATOR_PERIODS = {
  DAILY: 'daily',
  WEEKLY: 'weekly',
  MONTHLY: 'monthly',
  QUARTERLY: 'quarterly',
  YEARLY: 'yearly',
  SEASONAL: 'seasonal'
}

// Indicator display names (Spanish)
export const INDICATOR_DISPLAY_NAMES = {
  [INDICATOR_TYPES.YIELD]: 'Rendimiento',
  [INDICATOR_TYPES.PRODUCTIVITY_INDEX]: 'Índice de Productividad',
  [INDICATOR_TYPES.HARVEST_EFFICIENCY]: 'Eficiencia de Cosecha',

  [INDICATOR_TYPES.WATER_USE_EFFICIENCY]: 'Eficiencia en el Uso del Agua',
  [INDICATOR_TYPES.IRRIGATION_EFFICIENCY]: 'Eficiencia de Riego',
  [INDICATOR_TYPES.WATER_STRESS_INDEX]: 'Índice de Estrés Hídrico',
  [INDICATOR_TYPES.SOIL_WATER_DEFICIT]: 'Déficit Hídrico del Suelo',

  [INDICATOR_TYPES.SOIL_HEALTH_INDEX]: 'Índice de Salud del Suelo',
  [INDICATOR_TYPES.ORGANIC_MATTER]: 'Materia Orgánica',
  [INDICATOR_TYPES.SOIL_EROSION_RISK]: 'Riesgo de Erosión del Suelo',
  [INDICATOR_TYPES.SOIL_COMPACTION]: 'Compactación del Suelo',

  [INDICATOR_TYPES.HEAT_STRESS_DAYS]: 'Días de Estrés por Calor',
  [INDICATOR_TYPES.FROST_DAYS]: 'Días de Helada',
  [INDICATOR_TYPES.DROUGHT_INDEX]: 'Índice de Sequía',
  [INDICATOR_TYPES.CLIMATE_RESILIENCE]: 'Resiliencia Climática',

  [INDICATOR_TYPES.PROFIT_MARGIN]: 'Margen de Beneficio',
  [INDICATOR_TYPES.COST_EFFICIENCY]: 'Eficiencia de Costos',
  [INDICATOR_TYPES.RETURN_ON_INVESTMENT]: 'Retorno de la Inversión',
  [INDICATOR_TYPES.BREAK_EVEN_POINT]: 'Punto de Equilibrio',

  [INDICATOR_TYPES.CARBON_FOOTPRINT]: 'Huella de Carbono',
  [INDICATOR_TYPES.WATER_FOOTPRINT]: 'Huella Hídrica',
  [INDICATOR_TYPES.BIODIVERSITY_INDEX]: 'Índice de Biodiversidad',
  [INDICATOR_TYPES.SUSTAINABILITY_SCORE]: 'Puntuación de Sostenibilidad',

  [INDICATOR_TYPES.CROP_QUALITY_INDEX]: 'Índice de Calidad del Cultivo',
  [INDICATOR_TYPES.NUTRITIONAL_VALUE]: 'Valor Nutricional',
  [INDICATOR_TYPES.PEST_RESISTANCE]: 'Resistencia a Plagas',
  [INDICATOR_TYPES.DISEASE_RESISTANCE]: 'Resistencia a Enfermedades'
}

// Indicator category display names
export const INDICATOR_CATEGORY_DISPLAY_NAMES = {
  [INDICATOR_CATEGORIES.PRODUCTIVITY]: 'Productividad',
  [INDICATOR_CATEGORIES.WATER_MANAGEMENT]: 'Gestión del Agua',
  [INDICATOR_CATEGORIES.SOIL_HEALTH]: 'Salud del Suelo',
  [INDICATOR_CATEGORIES.CLIMATE]: 'Clima',
  [INDICATOR_CATEGORIES.ECONOMIC]: 'Económico',
  [INDICATOR_CATEGORIES.ENVIRONMENTAL]: 'Ambiental',
  [INDICATOR_CATEGORIES.QUALITY]: 'Calidad'
}

// Indicator utilities
export const indicatorUtils = {
  // Get indicator category
  getCategory: (indicatorType) => {
    return INDICATOR_CATEGORY_MAPPING[indicatorType] || null
  },

  // Get indicator unit
  getUnit: (indicatorType) => {
    return INDICATOR_UNITS[indicatorType] || ''
  },

  // Get indicator range
  getRange: (indicatorType) => {
    return INDICATOR_RANGES[indicatorType] || null
  },

  // Get display name
  getDisplayName: (indicatorType) => {
    return INDICATOR_DISPLAY_NAMES[indicatorType] || indicatorType
  },

  // Check if value is in optimal range
  isOptimal: (indicatorType, value) => {
    const range = indicatorUtils.getRange(indicatorType)
    if (!range || !range.optimal) return true

    return value >= range.optimal.min && value <= range.optimal.max
  },

  // Get status based on value
  getStatus: (indicatorType, value) => {
    const range = indicatorUtils.getRange(indicatorType)
    if (!range) return INDICATOR_STATUS.GOOD

    const optimal = range.optimal
    if (!optimal) return INDICATOR_STATUS.GOOD

    const optimalRange = optimal.max - optimal.min
    const deviation = Math.abs(value - ((optimal.min + optimal.max) / 2))

    if (deviation <= optimalRange * 0.1) return INDICATOR_STATUS.EXCELLENT
    if (deviation <= optimalRange * 0.25) return INDICATOR_STATUS.GOOD
    if (deviation <= optimalRange * 0.5) return INDICATOR_STATUS.FAIR
    if (deviation <= optimalRange) return INDICATOR_STATUS.POOR

    return INDICATOR_STATUS.CRITICAL
  },

  // Format indicator value with unit
  formatValue: (indicatorType, value, decimals = 2) => {
    if (value === null || value === undefined) return '--'

    const unit = indicatorUtils.getUnit(indicatorType)
    const formatted = Number(value).toFixed(decimals)

    return `${formatted}${unit ? ' ' + unit : ''}`
  },

  // Get indicators by category
  getIndicatorsByCategory: (category) => {
    return Object.keys(INDICATOR_CATEGORY_MAPPING).filter(
      indicatorType => INDICATOR_CATEGORY_MAPPING[indicatorType] === category
    )
  },

  // Validate indicator value
  validateValue: (indicatorType, value) => {
    const range = indicatorUtils.getRange(indicatorType)
    if (!range) return true // No validation if no range defined

    return value >= range.min && value <= range.max
  },

  // Calculate trend (positive, negative, neutral)
  calculateTrend: (currentValue, previousValue) => {
    if (!previousValue || previousValue === 0) return 'neutral'

    const change = ((currentValue - previousValue) / Math.abs(previousValue)) * 100

    if (change > 5) return 'positive'
    if (change < -5) return 'negative'
    return 'neutral'
  }
}

// Export all indicator constants and utilities
export {
    INDICATOR_CATEGORIES, INDICATOR_CATEGORY_DISPLAY_NAMES, INDICATOR_CATEGORY_MAPPING, INDICATOR_DISPLAY_NAMES, INDICATOR_PERIODS, INDICATOR_RANGES,
    INDICATOR_STATUS, INDICATOR_TYPES, INDICATOR_UNITS, indicatorUtils
}
