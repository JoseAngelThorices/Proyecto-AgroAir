// Array utility functions

// Group array items by key
export const groupBy = (array, key) => {
  return array.reduce((groups, item) => {
    const group = item[key]
    groups[group] = groups[group] || []
    groups[group].push(item)
    return groups
  }, {})
}

// Sort array by key
export const sortBy = (array, key, direction = 'asc') => {
  return [...array].sort((a, b) => {
    const aVal = a[key]
    const bVal = b[key]

    if (aVal < bVal) return direction === 'asc' ? -1 : 1
    if (aVal > bVal) return direction === 'asc' ? 1 : -1
    return 0
  })
}

// Remove duplicates from array
export const unique = (array, key = null) => {
  if (!key) return [...new Set(array)]

  const seen = new Set()
  return array.filter(item => {
    const val = item[key]
    if (seen.has(val)) return false
    seen.add(val)
    return true
  })
}

// Chunk array into smaller arrays
export const chunk = (array, size) => {
  const chunks = []
  for (let i = 0; i < array.length; i += size) {
    chunks.push(array.slice(i, i + size))
  }
  return chunks
}

// Find item by property
export const findBy = (array, key, value) => {
  return array.find(item => item[key] === value)
}

// Filter array by multiple criteria
export const filterBy = (array, criteria) => {
  return array.filter(item => {
    return Object.entries(criteria).every(([key, value]) => {
      if (typeof value === 'function') {
        return value(item[key])
      }
      return item[key] === value
    })
  })
}

// Paginate array
export const paginate = (array, page = 1, limit = 10) => {
  const offset = (page - 1) * limit
  const items = array.slice(offset, offset + limit)

  return {
    items,
    pagination: {
      page,
      limit,
      total: array.length,
      totalPages: Math.ceil(array.length / limit),
      hasNext: page < Math.ceil(array.length / limit),
      hasPrev: page > 1
    }
  }
}

// Shuffle array
export const shuffle = (array) => {
  const shuffled = [...array]
  for (let i = shuffled.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]]
  }
  return shuffled
}

// Get random item from array
export const random = (array) => {
  return array[Math.floor(Math.random() * array.length)]
}

// Check if arrays are equal
export const isEqual = (arr1, arr2) => {
  if (arr1.length !== arr2.length) return false
  return arr1.every((value, index) => value === arr2[index])
}

// Flatten nested arrays
export const flatten = (array) => {
  return array.reduce((flat, item) => {
    return flat.concat(Array.isArray(item) ? flatten(item) : item)
  }, [])
}

// Get intersection of arrays
export const intersection = (...arrays) => {
  if (arrays.length === 0) return []
  if (arrays.length === 1) return arrays[0]

  return arrays.reduce((acc, array) => {
    return acc.filter(item => array.includes(item))
  })
}

// Get difference of arrays
export const difference = (array1, array2) => {
  return array1.filter(item => !array2.includes(item))
}

// Get union of arrays
export const union = (...arrays) => {
  return [...new Set(arrays.flat())]
}