// Object utility functions

// Deep clone object
export const deepClone = (obj) => {
  if (obj === null || typeof obj !== 'object') return obj
  if (obj instanceof Date) return new Date(obj.getTime())
  if (obj instanceof Array) return obj.map(item => deepClone(item))

  const cloned = {}
  for (const key in obj) {
    if (obj.hasOwnProperty(key)) {
      cloned[key] = deepClone(obj[key])
    }
  }
  return cloned
}

// Check if object is empty
export const isEmpty = (obj) => {
  return obj && Object.keys(obj).length === 0 && obj.constructor === Object
}

// Get nested property value safely
export const get = (obj, path, defaultValue = undefined) => {
  const keys = path.split('.')
  let result = obj

  for (const key of keys) {
    if (result && typeof result === 'object' && key in result) {
      result = result[key]
    } else {
      return defaultValue
    }
  }

  return result
}

// Set nested property value
export const set = (obj, path, value) => {
  const keys = path.split('.')
  const lastKey = keys.pop()
  let current = obj

  for (const key of keys) {
    if (!(key in current) || typeof current[key] !== 'object') {
      current[key] = {}
    }
    current = current[key]
  }

  current[lastKey] = value
  return obj
}

// Pick properties from object
export const pick = (obj, keys) => {
  return keys.reduce((result, key) => {
    if (key in obj) {
      result[key] = obj[key]
    }
    return result
  }, {})
}

// Omit properties from object
export const omit = (obj, keys) => {
  const result = { ...obj }
  keys.forEach(key => delete result[key])
  return result
}

// Merge objects deeply
export const merge = (target, source) => {
  const result = { ...target }

  for (const key in source) {
    if (source.hasOwnProperty(key)) {
      if (typeof source[key] === 'object' && source[key] !== null &&
          typeof result[key] === 'object' && result[key] !== null) {
        result[key] = merge(result[key], source[key])
      } else {
        result[key] = source[key]
      }
    }
  }

  return result
}

// Check if objects are equal
export const isEqual = (obj1, obj2) => {
  const keys1 = Object.keys(obj1)
  const keys2 = Object.keys(obj2)

  if (keys1.length !== keys2.length) return false

  for (const key of keys1) {
    const val1 = obj1[key]
    const val2 = obj2[key]

    if (typeof val1 === 'object' && typeof val2 === 'object') {
      if (!isEqual(val1, val2)) return false
    } else if (val1 !== val2) {
      return false
    }
  }

  return true
}

// Transform object keys
export const transformKeys = (obj, transformFn) => {
  if (typeof obj !== 'object' || obj === null) return obj

  const transformed = {}
  for (const key in obj) {
    if (obj.hasOwnProperty(key)) {
      transformed[transformFn(key)] = typeof obj[key] === 'object'
        ? transformKeys(obj[key], transformFn)
        : obj[key]
    }
  }
  return transformed
}

// Flatten object to dot notation
export const flatten = (obj, prefix = '') => {
  const flattened = {}

  for (const key in obj) {
    if (obj.hasOwnProperty(key)) {
      const newKey = prefix ? `${prefix}.${key}` : key

      if (typeof obj[key] === 'object' && obj[key] !== null && !Array.isArray(obj[key])) {
        Object.assign(flattened, flatten(obj[key], newKey))
      } else {
        flattened[newKey] = obj[key]
      }
    }
  }

  return flattened
}

// Check if value is an object
export const isObject = (value) => {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
}

// Get object size (number of properties)
export const size = (obj) => {
  return Object.keys(obj).length
}

// Map object values
export const mapValues = (obj, fn) => {
  const result = {}
  for (const key in obj) {
    if (obj.hasOwnProperty(key)) {
      result[key] = fn(obj[key], key, obj)
    }
  }
  return result
}

// Map object keys
export const mapKeys = (obj, fn) => {
  const result = {}
  for (const key in obj) {
    if (obj.hasOwnProperty(key)) {
      result[fn(key, obj[key], obj)] = obj[key]
    }
  }
  return result
}