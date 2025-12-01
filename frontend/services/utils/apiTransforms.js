// Data transformation utilities for API responses

// Transform API response to camelCase
export const toCamelCase = (obj) => {
  if (obj === null || typeof obj !== 'object') {
    return obj
  }

  if (Array.isArray(obj)) {
    return obj.map(toCamelCase)
  }

  const transformed = {}
  for (const key in obj) {
    if (obj.hasOwnProperty(key)) {
      const camelKey = key.replace(/_([a-z])/g, (_, letter) => letter.toUpperCase())
      transformed[camelKey] = toCamelCase(obj[key])
    }
  }

  return transformed
}

// Transform object to snake_case for API requests
export const toSnakeCase = (obj) => {
  if (obj === null || typeof obj !== 'object') {
    return obj
  }

  if (Array.isArray(obj)) {
    return obj.map(toSnakeCase)
  }

  const transformed = {}
  for (const key in obj) {
    if (obj.hasOwnProperty(key)) {
      const snakeKey = key.replace(/[A-Z]/g, (letter) => `_${letter.toLowerCase()}`)
      transformed[snakeKey] = toSnakeCase(obj[key])
    }
  }

  return transformed
}

// Transform date strings to Date objects
export const transformDates = (obj, dateFields = []) => {
  if (obj === null || typeof obj !== 'object') {
    return obj
  }

  if (Array.isArray(obj)) {
    return obj.map(item => transformDates(item, dateFields))
  }

  const transformed = { ...obj }
  dateFields.forEach(field => {
    if (transformed[field] && typeof transformed[field] === 'string') {
      transformed[field] = new Date(transformed[field])
    }
  })

  return transformed
}

// Generic API response transformer
export const transformApiResponse = (response, options = {}) => {
  const {
    dateFields = ['created_at', 'updated_at', 'timestamp'],
    transformToCamel = true
  } = options

  let data = response.data || response

  // Transform to camelCase if requested
  if (transformToCamel) {
    data = toCamelCase(data)
  }

  // Transform date fields
  data = transformDates(data, dateFields)

  return {
    ...response,
    data
  }
}

// Prepare data for API request (camelCase to snake_case)
export const prepareApiRequest = (data, options = {}) => {
  const { dateFields = [] } = options

  let preparedData = data

  // Transform dates to ISO strings
  preparedData = transformDatesToISOString(preparedData, dateFields)

  // Transform to snake_case
  preparedData = toSnakeCase(preparedData)

  return preparedData
}

// Transform Date objects to ISO strings
const transformDatesToISOString = (obj, dateFields = []) => {
  if (obj === null || typeof obj !== 'object') {
    return obj
  }

  if (Array.isArray(obj)) {
    return obj.map(item => transformDatesToISOString(item, dateFields))
  }

  const transformed = { ...obj }
  dateFields.forEach(field => {
    if (transformed[field] instanceof Date) {
      transformed[field] = transformed[field].toISOString()
    }
  })

  return transformed
}

// Pagination transformer
export const transformPagination = (response) => {
  const { data, ...pagination } = response

  return {
    items: data,
    pagination: {
      ...pagination,
      hasNext: pagination.page < pagination.totalPages,
      hasPrev: pagination.page > 1
    }
  }
}