// Sensor-related constants

// Sensor types
export const SENSOR_TYPES = {
  TEMPERATURE: 'temperature',
  HUMIDITY: 'humidity',
  SOIL_MOISTURE: 'soil_moisture',
  SOIL_PH: 'soil_ph',
  SOIL_EC: 'soil_ec',
  RAINFALL: 'rainfall',
  WIND_SPEED: 'wind_speed',
  WIND_DIRECTION: 'wind_direction',
  SOLAR_RADIATION: 'solar_radiation',
  ATMOSPHERIC_PRESSURE: 'atmospheric_pressure',
  LEAF_WETNESS: 'leaf_wetness',
  SOIL_TEMPERATURE: 'soil_temperature',
  LIGHT_INTENSITY: 'light_intensity',
  CO2: 'co2',
  O2: 'o2',
  NITROGEN: 'nitrogen',
  PHOSPHORUS: 'phosphorus',
  POTASSIUM: 'potassium',
  CALCIUM: 'calcium',
  MAGNESIUM: 'magnesium',
  SULFUR: 'sulfur',
  IRON: 'iron',
  MANGANESE: 'manganese',
  ZINC: 'zinc',
  COPPER: 'copper',
  BORON: 'boron',
  CHLORINE: 'chlorine'
}

// Sensor categories
export const SENSOR_CATEGORIES = {
  WEATHER: 'weather',
  SOIL: 'soil',
  WATER: 'water',
  AIR: 'air',
  PLANT: 'plant',
  IRRIGATION: 'irrigation'
}

// Sensor category mappings
export const SENSOR_CATEGORY_MAPPING = {
  [SENSOR_TYPES.TEMPERATURE]: SENSOR_CATEGORIES.WEATHER,
  [SENSOR_TYPES.HUMIDITY]: SENSOR_CATEGORIES.WEATHER,
  [SENSOR_TYPES.RAINFALL]: SENSOR_CATEGORIES.WEATHER,
  [SENSOR_TYPES.WIND_SPEED]: SENSOR_CATEGORIES.WEATHER,
  [SENSOR_TYPES.WIND_DIRECTION]: SENSOR_CATEGORIES.WEATHER,
  [SENSOR_TYPES.SOLAR_RADIATION]: SENSOR_CATEGORIES.WEATHER,
  [SENSOR_TYPES.ATMOSPHERIC_PRESSURE]: SENSOR_CATEGORIES.WEATHER,
  [SENSOR_TYPES.LIGHT_INTENSITY]: SENSOR_CATEGORIES.WEATHER,

  [SENSOR_TYPES.SOIL_MOISTURE]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.SOIL_PH]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.SOIL_EC]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.SOIL_TEMPERATURE]: SENSOR_CATEGORIES.SOIL,

  [SENSOR_TYPES.LEAF_WETNESS]: SENSOR_CATEGORIES.PLANT,

  [SENSOR_TYPES.CO2]: SENSOR_CATEGORIES.AIR,
  [SENSOR_TYPES.O2]: SENSOR_CATEGORIES.AIR,

  [SENSOR_TYPES.NITROGEN]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.PHOSPHORUS]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.POTASSIUM]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.CALCIUM]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.MAGNESIUM]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.SULFUR]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.IRON]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.MANGANESE]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.ZINC]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.COPPER]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.BORON]: SENSOR_CATEGORIES.SOIL,
  [SENSOR_TYPES.CHLORINE]: SENSOR_CATEGORIES.SOIL
}

// Sensor units
export const SENSOR_UNITS = {
  [SENSOR_TYPES.TEMPERATURE]: '°C',
  [SENSOR_TYPES.HUMIDITY]: '%',
  [SENSOR_TYPES.SOIL_MOISTURE]: '%',
  [SENSOR_TYPES.SOIL_PH]: 'pH',
  [SENSOR_TYPES.SOIL_EC]: 'dS/m',
  [SENSOR_TYPES.RAINFALL]: 'mm',
  [SENSOR_TYPES.WIND_SPEED]: 'km/h',
  [SENSOR_TYPES.WIND_DIRECTION]: '°',
  [SENSOR_TYPES.SOLAR_RADIATION]: 'W/m²',
  [SENSOR_TYPES.ATMOSPHERIC_PRESSURE]: 'hPa',
  [SENSOR_TYPES.LEAF_WETNESS]: '%',
  [SENSOR_TYPES.SOIL_TEMPERATURE]: '°C',
  [SENSOR_TYPES.LIGHT_INTENSITY]: 'lux',
  [SENSOR_TYPES.CO2]: 'ppm',
  [SENSOR_TYPES.O2]: '%',
  [SENSOR_TYPES.NITROGEN]: 'mg/kg',
  [SENSOR_TYPES.PHOSPHORUS]: 'mg/kg',
  [SENSOR_TYPES.POTASSIUM]: 'mg/kg',
  [SENSOR_TYPES.CALCIUM]: 'mg/kg',
  [SENSOR_TYPES.MAGNESIUM]: 'mg/kg',
  [SENSOR_TYPES.SULFUR]: 'mg/kg',
  [SENSOR_TYPES.IRON]: 'mg/kg',
  [SENSOR_TYPES.MANGANESE]: 'mg/kg',
  [SENSOR_TYPES.ZINC]: 'mg/kg',
  [SENSOR_TYPES.COPPER]: 'mg/kg',
  [SENSOR_TYPES.BORON]: 'mg/kg',
  [SENSOR_TYPES.CHLORINE]: 'mg/kg'
}

// Sensor value ranges (typical agricultural ranges)
export const SENSOR_RANGES = {
  [SENSOR_TYPES.TEMPERATURE]: { min: -20, max: 60, optimal: { min: 15, max: 30 } },
  [SENSOR_TYPES.HUMIDITY]: { min: 0, max: 100, optimal: { min: 40, max: 80 } },
  [SENSOR_TYPES.SOIL_MOISTURE]: { min: 0, max: 100, optimal: { min: 20, max: 80 } },
  [SENSOR_TYPES.SOIL_PH]: { min: 0, max: 14, optimal: { min: 5.5, max: 7.5 } },
  [SENSOR_TYPES.SOIL_EC]: { min: 0, max: 10, optimal: { min: 0.8, max: 3.0 } },
  [SENSOR_TYPES.RAINFALL]: { min: 0, max: 500, optimal: null },
  [SENSOR_TYPES.WIND_SPEED]: { min: 0, max: 200, optimal: { min: 0, max: 20 } },
  [SENSOR_TYPES.WIND_DIRECTION]: { min: 0, max: 360, optimal: null },
  [SENSOR_TYPES.SOLAR_RADIATION]: { min: 0, max: 1500, optimal: { min: 200, max: 1000 } },
  [SENSOR_TYPES.ATMOSPHERIC_PRESSURE]: { min: 900, max: 1100, optimal: { min: 980, max: 1020 } },
  [SENSOR_TYPES.LEAF_WETNESS]: { min: 0, max: 100, optimal: { min: 0, max: 30 } },
  [SENSOR_TYPES.SOIL_TEMPERATURE]: { min: -10, max: 50, optimal: { min: 10, max: 25 } },
  [SENSOR_TYPES.LIGHT_INTENSITY]: { min: 0, max: 100000, optimal: { min: 10000, max: 50000 } },
  [SENSOR_TYPES.CO2]: { min: 0, max: 2000, optimal: { min: 300, max: 500 } },
  [SENSOR_TYPES.O2]: { min: 0, max: 25, optimal: { min: 19, max: 23 } },
  [SENSOR_TYPES.NITROGEN]: { min: 0, max: 500, optimal: { min: 20, max: 100 } },
  [SENSOR_TYPES.PHOSPHORUS]: { min: 0, max: 200, optimal: { min: 10, max: 50 } },
  [SENSOR_TYPES.POTASSIUM]: { min: 0, max: 1000, optimal: { min: 100, max: 300 } },
  [SENSOR_TYPES.CALCIUM]: { min: 0, max: 2000, optimal: { min: 500, max: 1500 } },
  [SENSOR_TYPES.MAGNESIUM]: { min: 0, max: 500, optimal: { min: 50, max: 200 } },
  [SENSOR_TYPES.SULFUR]: { min: 0, max: 200, optimal: { min: 10, max: 50 } },
  [SENSOR_TYPES.IRON]: { min: 0, max: 50, optimal: { min: 2, max: 20 } },
  [SENSOR_TYPES.MANGANESE]: { min: 0, max: 50, optimal: { min: 1, max: 10 } },
  [SENSOR_TYPES.ZINC]: { min: 0, max: 20, optimal: { min: 0.5, max: 5 } },
  [SENSOR_TYPES.COPPER]: { min: 0, max: 10, optimal: { min: 0.1, max: 2 } },
  [SENSOR_TYPES.BORON]: { min: 0, max: 5, optimal: { min: 0.2, max: 1 } },
  [SENSOR_TYPES.CHLORINE]: { min: 0, max: 100, optimal: { min: 5, max: 50 } }
}

// Sensor status
export const SENSOR_STATUS = {
  ACTIVE: 'active',
  INACTIVE: 'inactive',
  MAINTENANCE: 'maintenance',
  ERROR: 'error',
  OFFLINE: 'offline'
}

// Sensor reading frequencies (in minutes)
export const SENSOR_FREQUENCIES = {
  REAL_TIME: 1,
  HIGH: 5,
  MEDIUM: 15,
  LOW: 60,
  DAILY: 1440
}

// Sensor alert levels
export const ALERT_LEVELS = {
  CRITICAL_LOW: 'critical_low',
  LOW: 'low',
  NORMAL: 'normal',
  HIGH: 'high',
  CRITICAL_HIGH: 'critical_high'
}

// Sensor alert thresholds
export const ALERT_THRESHOLDS = {
  [SENSOR_TYPES.TEMPERATURE]: {
    [ALERT_LEVELS.CRITICAL_LOW]: -10,
    [ALERT_LEVELS.LOW]: 5,
    [ALERT_LEVELS.HIGH]: 35,
    [ALERT_LEVELS.CRITICAL_HIGH]: 45
  },
  [SENSOR_TYPES.HUMIDITY]: {
    [ALERT_LEVELS.CRITICAL_LOW]: 10,
    [ALERT_LEVELS.LOW]: 30,
    [ALERT_LEVELS.HIGH]: 90,
    [ALERT_LEVELS.CRITICAL_HIGH]: 95
  },
  [SENSOR_TYPES.SOIL_MOISTURE]: {
    [ALERT_LEVELS.CRITICAL_LOW]: 5,
    [ALERT_LEVELS.LOW]: 15,
    [ALERT_LEVELS.HIGH]: 85,
    [ALERT_LEVELS.CRITICAL_HIGH]: 95
  },
  [SENSOR_TYPES.SOIL_PH]: {
    [ALERT_LEVELS.CRITICAL_LOW]: 4.0,
    [ALERT_LEVELS.LOW]: 5.0,
    [ALERT_LEVELS.HIGH]: 8.0,
    [ALERT_LEVELS.CRITICAL_HIGH]: 9.0
  }
}

// Sensor display names (Spanish)
export const SENSOR_DISPLAY_NAMES = {
  [SENSOR_TYPES.TEMPERATURE]: 'Temperatura',
  [SENSOR_TYPES.HUMIDITY]: 'Humedad',
  [SENSOR_TYPES.SOIL_MOISTURE]: 'Humedad del Suelo',
  [SENSOR_TYPES.SOIL_PH]: 'pH del Suelo',
  [SENSOR_TYPES.SOIL_EC]: 'Conductividad Eléctrica',
  [SENSOR_TYPES.RAINFALL]: 'Precipitación',
  [SENSOR_TYPES.WIND_SPEED]: 'Velocidad del Viento',
  [SENSOR_TYPES.WIND_DIRECTION]: 'Dirección del Viento',
  [SENSOR_TYPES.SOLAR_RADIATION]: 'Radiación Solar',
  [SENSOR_TYPES.ATMOSPHERIC_PRESSURE]: 'Presión Atmosférica',
  [SENSOR_TYPES.LEAF_WETNESS]: 'Humedad de Hojas',
  [SENSOR_TYPES.SOIL_TEMPERATURE]: 'Temperatura del Suelo',
  [SENSOR_TYPES.LIGHT_INTENSITY]: 'Intensidad de Luz',
  [SENSOR_TYPES.CO2]: 'CO₂',
  [SENSOR_TYPES.O2]: 'O₂',
  [SENSOR_TYPES.NITROGEN]: 'Nitrógeno',
  [SENSOR_TYPES.PHOSPHORUS]: 'Fósforo',
  [SENSOR_TYPES.POTASSIUM]: 'Potasio',
  [SENSOR_TYPES.CALCIUM]: 'Calcio',
  [SENSOR_TYPES.MAGNESIUM]: 'Magnesio',
  [SENSOR_TYPES.SULFUR]: 'Azufre',
  [SENSOR_TYPES.IRON]: 'Hierro',
  [SENSOR_TYPES.MANGANESE]: 'Manganeso',
  [SENSOR_TYPES.ZINC]: 'Zinc',
  [SENSOR_TYPES.COPPER]: 'Cobre',
  [SENSOR_TYPES.BORON]: 'Boro',
  [SENSOR_TYPES.CHLORINE]: 'Cloro'
}

// Sensor category display names
export const SENSOR_CATEGORY_DISPLAY_NAMES = {
  [SENSOR_CATEGORIES.WEATHER]: 'Meteorológicos',
  [SENSOR_CATEGORIES.SOIL]: 'Suelo',
  [SENSOR_CATEGORIES.WATER]: 'Agua',
  [SENSOR_CATEGORIES.AIR]: 'Aire',
  [SENSOR_CATEGORIES.PLANT]: 'Planta',
  [SENSOR_CATEGORIES.IRRIGATION]: 'Riego'
}

// Sensor utilities
export const sensorUtils = {
  // Get sensor category
  getCategory: (sensorType) => {
    return SENSOR_CATEGORY_MAPPING[sensorType] || null
  },

  // Get sensor unit
  getUnit: (sensorType) => {
    return SENSOR_UNITS[sensorType] || ''
  },

  // Get sensor range
  getRange: (sensorType) => {
    return SENSOR_RANGES[sensorType] || null
  },

  // Get display name
  getDisplayName: (sensorType) => {
    return SENSOR_DISPLAY_NAMES[sensorType] || sensorType
  },

  // Check if value is in optimal range
  isOptimal: (sensorType, value) => {
    const range = sensorUtils.getRange(sensorType)
    if (!range || !range.optimal) return true

    return value >= range.optimal.min && value <= range.optimal.max
  },

  // Get alert level for value
  getAlertLevel: (sensorType, value) => {
    const thresholds = ALERT_THRESHOLDS[sensorType]
    if (!thresholds) return ALERT_LEVELS.NORMAL

    if (value <= thresholds[ALERT_LEVELS.CRITICAL_LOW]) return ALERT_LEVELS.CRITICAL_LOW
    if (value <= thresholds[ALERT_LEVELS.LOW]) return ALERT_LEVELS.LOW
    if (value >= thresholds[ALERT_LEVELS.CRITICAL_HIGH]) return ALERT_LEVELS.CRITICAL_HIGH
    if (value >= thresholds[ALERT_LEVELS.HIGH]) return ALERT_LEVELS.HIGH

    return ALERT_LEVELS.NORMAL
  },

  // Format sensor value with unit
  formatValue: (sensorType, value, decimals = 2) => {
    if (value === null || value === undefined) return '--'

    const unit = sensorUtils.getUnit(sensorType)
    const formatted = Number(value).toFixed(decimals)

    return `${formatted}${unit ? ' ' + unit : ''}`
  },

  // Get sensors by category
  getSensorsByCategory: (category) => {
    return Object.keys(SENSOR_CATEGORY_MAPPING).filter(
      sensorType => SENSOR_CATEGORY_MAPPING[sensorType] === category
    )
  },

  // Validate sensor value
  validateValue: (sensorType, value) => {
    const range = sensorUtils.getRange(sensorType)
    if (!range) return true // No validation if no range defined

    return value >= range.min && value <= range.max
  }
}

// Export all sensor constants and utilities
export {
    ALERT_LEVELS,
    ALERT_THRESHOLDS, SENSOR_CATEGORIES, SENSOR_CATEGORY_DISPLAY_NAMES, SENSOR_CATEGORY_MAPPING, SENSOR_DISPLAY_NAMES, SENSOR_FREQUENCIES, SENSOR_RANGES,
    SENSOR_STATUS, SENSOR_TYPES, SENSOR_UNITS, sensorUtils
}
