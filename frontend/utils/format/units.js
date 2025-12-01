// Unit conversion utilities

// Temperature conversions
export const temperature = {
  celsiusToFahrenheit: (celsius) => (celsius * 9/5) + 32,
  fahrenheitToCelsius: (fahrenheit) => (fahrenheit - 32) * 5/9,
  celsiusToKelvin: (celsius) => celsius + 273.15,
  kelvinToCelsius: (kelvin) => kelvin - 273.15,
  fahrenheitToKelvin: (fahrenheit) => (fahrenheit - 32) * 5/9 + 273.15,
  kelvinToFahrenheit: (kelvin) => (kelvin - 273.15) * 9/5 + 32
}

// Length conversions
export const length = {
  metersToFeet: (meters) => meters * 3.28084,
  feetToMeters: (feet) => feet / 3.28084,
  metersToInches: (meters) => meters * 39.3701,
  inchesToMeters: (inches) => inches / 39.3701,
  kilometersToMiles: (km) => km * 0.621371,
  milesToKilometers: (miles) => miles / 0.621371,
  metersToYards: (meters) => meters * 1.09361,
  yardsToMeters: (yards) => yards / 1.09361
}

// Area conversions
export const area = {
  squareMetersToHectares: (sqm) => sqm / 10000,
  hectaresToSquareMeters: (hectares) => hectares * 10000,
  squareMetersToAcres: (sqm) => sqm * 0.000247105,
  acresToSquareMeters: (acres) => acres / 0.000247105,
  squareFeetToSquareMeters: (sqft) => sqft * 0.092903,
  squareMetersToSquareFeet: (sqm) => sqm / 0.092903
}

// Weight conversions
export const weight = {
  kilogramsToPounds: (kg) => kg * 2.20462,
  poundsToKilograms: (lbs) => lbs / 2.20462,
  kilogramsToOunces: (kg) => kg * 35.274,
  ouncesToKilograms: (oz) => oz / 35.274,
  gramsToOunces: (g) => g * 0.035274,
  ouncesToGrams: (oz) => oz / 0.035274,
  kilogramsToTonnes: (kg) => kg / 1000,
  tonnesToKilograms: (tonnes) => tonnes * 1000
}

// Volume conversions
export const volume = {
  litersToGallons: (liters) => liters * 0.264172,
  gallonsToLiters: (gallons) => gallons / 0.264172,
  cubicMetersToCubicFeet: (cum) => cum * 35.3147,
  cubicFeetToCubicMeters: (cuft) => cuft / 35.3147,
  litersToCubicMeters: (liters) => liters / 1000,
  cubicMetersToLiters: (cum) => cum * 1000
}

// Pressure conversions
export const pressure = {
  pascalsToPsi: (pa) => pa * 0.000145038,
  psiToPascals: (psi) => psi / 0.000145038,
  pascalsToBar: (pa) => pa / 100000,
  barToPascals: (bar) => bar * 100000,
  pascalsToAtmospheres: (pa) => pa / 101325,
  atmospheresToPascals: (atm) => atm * 101325
}

// Speed conversions
export const speed = {
  metersPerSecondToKmh: (mps) => mps * 3.6,
  kmhToMetersPerSecond: (kmh) => kmh / 3.6,
  metersPerSecondToMph: (mps) => mps * 2.23694,
  mphToMetersPerSecond: (mph) => mph / 2.23694,
  kmhToMph: (kmh) => kmh * 0.621371,
  mphToKmh: (mph) => mph / 0.621371
}

// Energy conversions
export const energy = {
  joulesToCalories: (joules) => joules / 4184,
  caloriesToJoules: (calories) => calories * 4184,
  joulesToKwh: (joules) => joules / 3600000,
  kwhToJoules: (kwh) => kwh * 3600000,
  joulesToBtu: (joules) => joules * 0.000947817,
  btuToJoules: (btu) => btu / 0.000947817
}

// Generic conversion function
export const convert = (value, fromUnit, toUnit, category) => {
  if (!conversions[category] || !conversions[category][`${fromUnit}To${toUnit}`]) {
    throw new Error(`Conversion from ${fromUnit} to ${toUnit} in category ${category} not supported`)
  }

  return conversions[category][`${fromUnit}To${toUnit}`](value)
}

// Available conversions object
const conversions = {
  temperature,
  length,
  area,
  weight,
  volume,
  pressure,
  speed,
  energy
}

// Get available units for a category
export const getAvailableUnits = (category) => {
  if (!conversions[category]) return []

  const functions = Object.keys(conversions[category])
  const units = new Set()

  functions.forEach(funcName => {
    const match = funcName.match(/^(\w+)To(\w+)$/)
    if (match) {
      units.add(match[1].toLowerCase())
      units.add(match[2].toLowerCase())
    }
  })

  return Array.from(units)
}

// Format unit value
export const formatUnit = (value, unit, decimals = 2) => {
  if (value === null || value === undefined || isNaN(value)) return `0 ${unit}`
  return `${value.toFixed(decimals)} ${unit}`
}