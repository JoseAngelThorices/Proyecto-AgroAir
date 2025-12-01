// Validation utilities

// Email validation
export const isValidEmail = (email) => {
  if (!email || typeof email !== 'string') return false

  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailRegex.test(email.trim())
}

// Phone number validation (basic)
export const isValidPhone = (phone) => {
  if (!phone || typeof phone !== 'string') return false

  // Remove all non-digit characters
  const digitsOnly = phone.replace(/\D/g, '')

  // Check if it has 10-15 digits (international format)
  return digitsOnly.length >= 10 && digitsOnly.length <= 15
}

// URL validation
export const isValidUrl = (url) => {
  if (!url || typeof url !== 'string') return false

  try {
    new URL(url)
    return true
  } catch {
    return false
  }
}

// Password strength validation
export const validatePasswordStrength = (password) => {
  if (!password || typeof password !== 'string') {
    return { isValid: false, score: 0, feedback: ['Password is required'] }
  }

  const feedback = []
  let score = 0

  // Length check
  if (password.length < 8) {
    feedback.push('Password must be at least 8 characters long')
  } else if (password.length >= 12) {
    score += 1
  } else {
    score += 0.5
  }

  // Lowercase check
  if (!/[a-z]/.test(password)) {
    feedback.push('Password must contain at least one lowercase letter')
  } else {
    score += 1
  }

  // Uppercase check
  if (!/[A-Z]/.test(password)) {
    feedback.push('Password must contain at least one uppercase letter')
  } else {
    score += 1
  }

  // Number check
  if (!/\d/.test(password)) {
    feedback.push('Password must contain at least one number')
  } else {
    score += 1
  }

  // Special character check
  if (!/[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password)) {
    feedback.push('Password must contain at least one special character')
  } else {
    score += 1
  }

  // Common patterns check
  if (/(.)\1{2,}/.test(password)) {
    feedback.push('Password should not contain repeated characters')
    score -= 0.5
  }

  if (/123|abc|qwe|password|admin/i.test(password)) {
    feedback.push('Password contains common patterns')
    score -= 0.5
  }

  const isValid = feedback.length === 0 && score >= 4

  return {
    isValid,
    score: Math.max(0, Math.min(5, score)),
    feedback,
    strength: score >= 4 ? 'strong' : score >= 3 ? 'medium' : 'weak'
  }
}

// Required field validation
export const isRequired = (value) => {
  if (value === null || value === undefined) return false
  if (typeof value === 'string') return value.trim().length > 0
  if (Array.isArray(value)) return value.length > 0
  return true
}

// Minimum length validation
export const minLength = (value, min) => {
  if (!value) return min === 0
  if (typeof value === 'string' || Array.isArray(value)) {
    return value.length >= min
  }
  return true
}

// Maximum length validation
export const maxLength = (value, max) => {
  if (!value) return true
  if (typeof value === 'string' || Array.isArray(value)) {
    return value.length <= max
  }
  return true
}

// Numeric validation
export const isNumeric = (value) => {
  if (value === null || value === undefined || value === '') return false
  return !isNaN(value) && !isNaN(parseFloat(value))
}

// Integer validation
export const isInteger = (value) => {
  if (!isNumeric(value)) return false
  return Number.isInteger(Number(value))
}

// Range validation
export const inRange = (value, min, max) => {
  if (!isNumeric(value)) return false
  const num = Number(value)
  return num >= min && num <= max
}

// Date validation
export const isValidDate = (date) => {
  if (!date) return false
  const d = new Date(date)
  return d instanceof Date && !isNaN(d)
}

// Future date validation
export const isFutureDate = (date) => {
  if (!isValidDate(date)) return false
  const d = new Date(date)
  const now = new Date()
  return d > now
}

// Past date validation
export const isPastDate = (date) => {
  if (!isValidDate(date)) return false
  const d = new Date(date)
  const now = new Date()
  return d < now
}

// File size validation (in bytes)
export const validateFileSize = (file, maxSizeInBytes) => {
  if (!file || !file.size) return false
  return file.size <= maxSizeInBytes
}

// File type validation
export const validateFileType = (file, allowedTypes) => {
  if (!file || !file.type) return false
  return allowedTypes.includes(file.type)
}

// Image dimensions validation
export const validateImageDimensions = (file, maxWidth, maxHeight) => {
  return new Promise((resolve) => {
    if (!file || !file.type.startsWith('image/')) {
      resolve(false)
      return
    }

    const img = new Image()
    img.onload = () => {
      resolve(img.width <= maxWidth && img.height <= maxHeight)
    }
    img.onerror = () => resolve(false)
    img.src = URL.createObjectURL(file)
  })
}

// JSON validation
export const isValidJSON = (str) => {
  if (!str || typeof str !== 'string') return false

  try {
    JSON.parse(str)
    return true
  } catch {
    return false
  }
}

// UUID validation
export const isValidUUID = (uuid) => {
  if (!uuid || typeof uuid !== 'string') return false

  const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i
  return uuidRegex.test(uuid)
}

// Credit card number validation (basic Luhn algorithm)
export const isValidCreditCard = (number) => {
  if (!number || typeof number !== 'string') return false

  // Remove spaces and dashes
  const cleaned = number.replace(/[\s-]/g, '')

  // Check if all digits
  if (!/^\d+$/.test(cleaned)) return false

  // Luhn algorithm
  let sum = 0
  let shouldDouble = false

  for (let i = cleaned.length - 1; i >= 0; i--) {
    let digit = parseInt(cleaned.charAt(i))

    if (shouldDouble) {
      digit *= 2
      if (digit > 9) digit -= 9
    }

    sum += digit
    shouldDouble = !shouldDouble
  }

  return sum % 10 === 0
}

// Postal code validation (basic)
export const isValidPostalCode = (postalCode, country = 'ES') => {
  if (!postalCode || typeof postalCode !== 'string') return false

  const patterns = {
    ES: /^\d{5}$/, // Spain: 5 digits
    US: /^\d{5}(-\d{4})?$/, // US: 5 digits or 5-4
    GB: /^[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}$/i, // UK
    DE: /^\d{5}$/, // Germany: 5 digits
    FR: /^\d{5}$/, // France: 5 digits
    IT: /^\d{5}$/, // Italy: 5 digits
    CA: /^[A-Z]\d[A-Z] ?\d[A-Z]\d$/i // Canada
  }

  const pattern = patterns[country.toUpperCase()]
  return pattern ? pattern.test(postalCode) : true // Default to valid if country not found
}

// Tax ID validation (basic Spanish NIF/NIE)
export const isValidSpanishTaxId = (taxId) => {
  if (!taxId || typeof taxId !== 'string') return false

  const nifRegex = /^\d{8}[A-Z]$/
  const nieRegex = /^[XYZ]\d{7}[A-Z]$/

  if (!nifRegex.test(taxId) && !nieRegex.test(taxId)) return false

  // Calculate check digit
  const letters = 'TRWAGMYFPDXBNJZSQVHLCKE'
  const number = taxId.slice(0, -1).replace(/[XYZ]/, (match) => {
    return { X: '0', Y: '1', Z: '2' }[match]
  })

  const expectedLetter = letters[parseInt(number) % 23]
  return taxId.slice(-1).toUpperCase() === expectedLetter
}

// Custom validation rule builder
export const createValidationRule = (validator, message) => {
  return (value) => {
    const isValid = validator(value)
    return {
      isValid,
      message: isValid ? null : message
    }
  }
}

// Validation schema runner
export const validateSchema = (data, schema) => {
  const errors = {}
  let isValid = true

  for (const [field, rules] of Object.entries(schema)) {
    const value = data[field]
    const fieldErrors = []

    for (const rule of rules) {
      const result = rule(value)
      if (!result.isValid) {
        fieldErrors.push(result.message)
        isValid = false
      }
    }

    if (fieldErrors.length > 0) {
      errors[field] = fieldErrors
    }
  }

  return { isValid, errors }
}