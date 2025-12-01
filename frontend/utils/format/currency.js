// Currency formatting utilities

const CURRENCY_SYMBOLS = {
  USD: '$',
  EUR: '€',
  GBP: '£',
  JPY: '¥',
  CAD: 'C$',
  AUD: 'A$',
  CHF: 'CHF',
  CNY: '¥',
  SEK: 'kr',
  NZD: 'NZ$',
  MXN: '$',
  SGD: 'S$',
  HKD: 'HK$',
  NOK: 'kr',
  KRW: '₩',
  TRY: '₺',
  RUB: '₽',
  INR: '₹',
  BRL: 'R$',
  ZAR: 'R'
}

// Format currency with symbol
export const formatCurrency = (amount, currency = 'USD', locale = 'en-US') => {
  if (amount === null || amount === undefined || isNaN(amount)) {
    return `${CURRENCY_SYMBOLS[currency] || currency}0.00`
  }

  try {
    return new Intl.NumberFormat(locale, {
      style: 'currency',
      currency: currency
    }).format(amount)
  } catch (error) {
    // Fallback for unsupported currencies
    const symbol = CURRENCY_SYMBOLS[currency] || currency
    return `${symbol}${amount.toFixed(2)}`
  }
}

// Format currency without symbol (just number)
export const formatCurrencyValue = (amount, decimals = 2, locale = 'en-US') => {
  if (amount === null || amount === undefined || isNaN(amount)) return '0.00'

  return new Intl.NumberFormat(locale, {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals
  }).format(amount)
}

// Convert between currencies (simplified - would need real exchange rates)
export const convertCurrency = (amount, fromCurrency, toCurrency, exchangeRate = 1) => {
  if (amount === null || amount === undefined || isNaN(amount)) return 0
  return amount * exchangeRate
}

// Get currency symbol
export const getCurrencySymbol = (currency) => {
  return CURRENCY_SYMBOLS[currency] || currency
}

// Parse currency string to number
export const parseCurrency = (currencyString) => {
  if (!currencyString) return 0

  // Remove currency symbols and separators
  const cleaned = currencyString
    .replace(/[$€£¥₹₽₩₺krRCHF]/g, '') // Remove common symbols
    .replace(/[,\s]/g, '') // Remove commas and spaces
    .replace(/(\d)\.(\d)\.(\d)/g, '$1$2.$3') // Handle European formatting

  return parseFloat(cleaned) || 0
}

// Format price range
export const formatPriceRange = (min, max, currency = 'USD', locale = 'en-US') => {
  const minFormatted = formatCurrency(min, currency, locale)
  const maxFormatted = formatCurrency(max, currency, locale)
  return `${minFormatted} - ${maxFormatted}`
}

// Calculate discount percentage
export const calculateDiscount = (originalPrice, discountedPrice) => {
  if (originalPrice === 0) return 0
  return Math.round(((originalPrice - discountedPrice) / originalPrice) * 100)
}

// Format discount
export const formatDiscount = (percentage) => {
  return `${percentage}% off`
}

// Calculate tax
export const calculateTax = (amount, taxRate) => {
  if (amount === null || amount === undefined || isNaN(amount)) return 0
  return amount * (taxRate / 100)
}

// Format with tax
export const formatWithTax = (amount, taxRate, currency = 'USD', locale = 'en-US') => {
  const taxAmount = calculateTax(amount, taxRate)
  const total = amount + taxAmount

  return {
    subtotal: formatCurrency(amount, currency, locale),
    tax: formatCurrency(taxAmount, currency, locale),
    total: formatCurrency(total, currency, locale)
  }
}