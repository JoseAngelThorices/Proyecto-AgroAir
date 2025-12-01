// String utility functions

// Capitalize first letter
export const capitalize = (str) => {
  if (!str) return str
  return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase()
}

// Convert to title case
export const titleCase = (str) => {
  if (!str) return str
  return str.split(' ')
    .map(word => capitalize(word))
    .join(' ')
}

// Convert camelCase to kebab-case
export const camelToKebab = (str) => {
  return str.replace(/([a-z0-9]|(?=[A-Z]))([A-Z])/g, '$1-$2').toLowerCase()
}

// Convert kebab-case to camelCase
export const kebabToCamel = (str) => {
  return str.replace(/-([a-z])/g, (_, letter) => letter.toUpperCase())
}

// Convert snake_case to camelCase
export const snakeToCamel = (str) => {
  return str.replace(/_([a-z])/g, (_, letter) => letter.toUpperCase())
}

// Convert camelCase to snake_case
export const camelToSnake = (str) => {
  return str.replace(/[A-Z]/g, letter => `_${letter.toLowerCase()}`)
}

// Truncate string with ellipsis
export const truncate = (str, length = 50, suffix = '...') => {
  if (!str || str.length <= length) return str
  return str.substring(0, length - suffix.length) + suffix
}

// Remove HTML tags
export const stripHtml = (str) => {
  if (!str) return str
  return str.replace(/<[^>]*>/g, '')
}

// Slugify string
export const slugify = (str) => {
  if (!str) return str
  return str
    .toLowerCase()
    .trim()
    .replace(/[^\w\s-]/g, '')
    .replace(/[\s_-]+/g, '-')
    .replace(/^-+|-+$/g, '')
}

// Generate random string
export const random = (length = 8) => {
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
  let result = ''
  for (let i = 0; i < length; i++) {
    result += chars.charAt(Math.floor(Math.random() * chars.length))
  }
  return result
}

// Check if string is email
export const isEmail = (str) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailRegex.test(str)
}

// Check if string is URL
export const isUrl = (str) => {
  try {
    new URL(str)
    return true
  } catch {
    return false
  }
}

// Check if string contains only numbers
export const isNumeric = (str) => {
  return /^\d+$/.test(str)
}

// Check if string is empty or whitespace
export const isEmpty = (str) => {
  return !str || str.trim().length === 0
}

// Remove extra whitespace
export const normalizeWhitespace = (str) => {
  if (!str) return str
  return str.replace(/\s+/g, ' ').trim()
}

// Extract numbers from string
export const extractNumbers = (str) => {
  if (!str) return []
  const matches = str.match(/\d+/g)
  return matches ? matches.map(Number) : []
}

// Format phone number
export const formatPhone = (phone) => {
  if (!phone) return phone
  const cleaned = phone.replace(/\D/g, '')
  const match = cleaned.match(/^(\d{3})(\d{3})(\d{4})$/)
  if (match) {
    return `(${match[1]}) ${match[2]}-${match[3]}`
  }
  return phone
}

// Mask sensitive data
export const mask = (str, visibleStart = 4, visibleEnd = 4, maskChar = '*') => {
  if (!str || str.length <= visibleStart + visibleEnd) return str

  const start = str.substring(0, visibleStart)
  const end = str.substring(str.length - visibleEnd)
  const maskLength = str.length - visibleStart - visibleEnd
  const maskStr = maskChar.repeat(maskLength)

  return `${start}${maskStr}${end}`
}

// Check if string contains substring (case insensitive)
export const contains = (str, substring) => {
  if (!str || !substring) return false
  return str.toLowerCase().includes(substring.toLowerCase())
}

// Get initials from name
export const getInitials = (name) => {
  if (!name) return ''
  return name
    .split(' ')
    .map(word => word.charAt(0))
    .join('')
    .toUpperCase()
    .substring(0, 2)
}