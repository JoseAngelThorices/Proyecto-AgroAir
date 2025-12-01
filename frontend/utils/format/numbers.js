// Number formatting utilities

// Format number with commas
export const formatNumber = (num, locale = 'en-US') => {
  if (num === null || num === undefined || isNaN(num)) return '0'
  return new Intl.NumberFormat(locale).format(num)
}

// Format currency
export const formatCurrency = (amount, currency = 'USD', locale = 'en-US') => {
  if (amount === null || amount === undefined || isNaN(amount)) return '$0.00'
  return new Intl.NumberFormat(locale, {
    style: 'currency',
    currency: currency
  }).format(amount)
}

// Format percentage
export const formatPercent = (value, decimals = 2, locale = 'en-US') => {
  if (value === null || value === undefined || isNaN(value)) return '0%'
  return new Intl.NumberFormat(locale, {
    style: 'percent',
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals
  }).format(value / 100)
}

// Format file size
export const formatFileSize = (bytes, decimals = 2) => {
  if (bytes === 0) return '0 Bytes'

  const k = 1024
  const dm = decimals < 0 ? 0 : decimals
  const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB', 'PB', 'EB', 'ZB', 'YB']

  const i = Math.floor(Math.log(bytes) / Math.log(k))

  return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i]
}

// Round to decimal places
export const round = (num, decimals = 2) => {
  if (num === null || num === undefined || isNaN(num)) return 0
  return Number(Math.round(Number(num + 'e' + decimals)) + 'e-' + decimals)
}

// Clamp number between min and max
export const clamp = (num, min, max) => {
  return Math.min(Math.max(num, min), max)
}

// Check if number is between range
export const isBetween = (num, min, max) => {
  return num >= min && num <= max
}

// Generate random number between min and max
export const random = (min = 0, max = 1) => {
  return Math.random() * (max - min) + min
}

// Generate random integer between min and max
export const randomInt = (min, max) => {
  return Math.floor(Math.random() * (max - min + 1)) + min
}

// Calculate percentage
export const percentage = (value, total, decimals = 2) => {
  if (total === 0) return 0
  return round((value / total) * 100, decimals)
}

// Add thousands separator
export const addThousandsSeparator = (num, separator = ',') => {
  if (num === null || num === undefined || isNaN(num)) return '0'
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, separator)
}

// Remove non-numeric characters except decimal point
export const sanitizeNumber = (str) => {
  if (!str) return ''
  return str.replace(/[^0-9.-]/g, '')
}

// Parse number safely
export const parseNumber = (value, defaultValue = 0) => {
  if (value === null || value === undefined) return defaultValue
  const parsed = parseFloat(value)
  return isNaN(parsed) ? defaultValue : parsed
}

// Check if value is a valid number
export const isValidNumber = (value) => {
  return !isNaN(value) && !isNaN(parseFloat(value))
}