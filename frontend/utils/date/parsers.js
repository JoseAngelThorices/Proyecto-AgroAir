// Date parsing utilities

// Parse date string to Date object
export const parseDate = (dateString, format = 'ISO') => {
  if (!dateString) return null

  try {
    if (format === 'ISO') {
      return new Date(dateString)
    }

    // Handle common formats
    const formats = {
      'DD/MM/YYYY': /^(\d{2})\/(\d{2})\/(\d{4})$/,
      'MM/DD/YYYY': /^(\d{2})\/(\d{2})\/(\d{4})$/,
      'YYYY-MM-DD': /^(\d{4})-(\d{2})-(\d{2})$/,
      'DD-MM-YYYY': /^(\d{2})-(\d{2})-(\d{4})$/
    }

    const regex = formats[format]
    if (!regex) return new Date(dateString)

    const match = dateString.match(regex)
    if (!match) return null

    let year, month, day

    switch (format) {
      case 'DD/MM/YYYY':
      case 'DD-MM-YYYY':
        [, day, month, year] = match
        break
      case 'MM/DD/YYYY':
        [, month, day, year] = match
        break
      case 'YYYY-MM-DD':
        [, year, month, day] = match
        break
    }

    return new Date(parseInt(year), parseInt(month) - 1, parseInt(day))
  } catch (error) {
    console.warn('Error parsing date:', error)
    return null
  }
}

// Parse time string to Date object
export const parseTime = (timeString) => {
  if (!timeString) return null

  try {
    const [hours, minutes, seconds] = timeString.split(':').map(Number)
    const date = new Date()
    date.setHours(hours || 0, minutes || 0, seconds || 0, 0)
    return date
  } catch (error) {
    console.warn('Error parsing time:', error)
    return null
  }
}

// Parse date and time string
export const parseDateTime = (dateTimeString, separator = ' ') => {
  if (!dateTimeString) return null

  try {
    const [datePart, timePart] = dateTimeString.split(separator)
    const date = parseDate(datePart)
    if (!date) return null

    if (timePart) {
      const time = parseTime(timePart)
      if (time) {
        date.setHours(time.getHours(), time.getMinutes(), time.getSeconds())
      }
    }

    return date
  } catch (error) {
    console.warn('Error parsing date time:', error)
    return null
  }
}

// Parse relative time strings (e.g., "2 hours ago", "in 3 days")
export const parseRelativeTime = (relativeString) => {
  if (!relativeString) return null

  try {
    const now = new Date()
    const regex = /^(\d+)\s+(second|minute|hour|day|week|month|year)s?\s+(ago|from now)$/i
    const match = relativeString.match(regex)

    if (!match) return null

    const [, amount, unit, direction] = match
    const multiplier = direction === 'ago' ? -1 : 1
    const value = parseInt(amount) * multiplier

    return addTime(now, value, unit)
  } catch (error) {
    console.warn('Error parsing relative time:', error)
    return null
  }
}

// Parse duration string (e.g., "2h 30m", "1d 5h")
export const parseDuration = (durationString) => {
  if (!durationString) return null

  try {
    const regex = /(\d+)\s*(d|h|m|s)/gi
    let totalMs = 0
    let match

    while ((match = regex.exec(durationString)) !== null) {
      const [, amount, unit] = match
      const value = parseInt(amount)

      switch (unit.toLowerCase()) {
        case 'd':
          totalMs += value * 24 * 60 * 60 * 1000
          break
        case 'h':
          totalMs += value * 60 * 60 * 1000
          break
        case 'm':
          totalMs += value * 60 * 1000
          break
        case 's':
          totalMs += value * 1000
          break
      }
    }

    return totalMs
  } catch (error) {
    console.warn('Error parsing duration:', error)
    return null
  }
}

// Parse date range string (e.g., "2023-01-01 to 2023-01-31")
export const parseDateRange = (rangeString, separator = 'to') => {
  if (!rangeString) return null

  try {
    const [startStr, endStr] = rangeString.split(separator).map(s => s.trim())
    const start = parseDate(startStr)
    const end = parseDate(endStr)

    if (!start || !end) return null

    return { start, end }
  } catch (error) {
    console.warn('Error parsing date range:', error)
    return null
  }
}

// Validate date string
export const isValidDate = (dateString, format = 'ISO') => {
  return parseDate(dateString, format) !== null
}

// Validate time string
export const isValidTime = (timeString) => {
  return parseTime(timeString) !== null
}

// Validate date time string
export const isValidDateTime = (dateTimeString, separator = ' ') => {
  return parseDateTime(dateTimeString, separator) !== null
}

// Helper function (assuming it's imported from formatters)
const addTime = (date, amount, unit) => {
  const d = new Date(date)
  switch (unit) {
    case 'years':
    case 'year':
      d.setFullYear(d.getFullYear() + amount)
      break
    case 'months':
    case 'month':
      d.setMonth(d.getMonth() + amount)
      break
    case 'weeks':
    case 'week':
      d.setDate(d.getDate() + (amount * 7))
      break
    case 'days':
    case 'day':
      d.setDate(d.getDate() + amount)
      break
    case 'hours':
    case 'hour':
      d.setHours(d.getHours() + amount)
      break
    case 'minutes':
    case 'minute':
      d.setMinutes(d.getMinutes() + amount)
      break
    case 'seconds':
    case 'second':
      d.setSeconds(d.getSeconds() + amount)
      break
  }
  return d
}