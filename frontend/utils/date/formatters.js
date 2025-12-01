// Date formatting utilities

// Format date to locale string
export const formatDate = (date, locale = 'en-US', options = {}) => {
  if (!date) return ''

  const dateObj = new Date(date)
  if (isNaN(dateObj.getTime())) return ''

  const defaultOptions = {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  }

  return new Intl.DateTimeFormat(locale, { ...defaultOptions, ...options }).format(dateObj)
}

// Format time
export const formatTime = (date, locale = 'en-US', options = {}) => {
  if (!date) return ''

  const dateObj = new Date(date)
  if (isNaN(dateObj.getTime())) return ''

  const defaultOptions = {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  }

  return new Intl.DateTimeFormat(locale, { ...defaultOptions, ...options }).format(dateObj)
}

// Format date and time
export const formatDateTime = (date, locale = 'en-US', options = {}) => {
  if (!date) return ''

  const dateObj = new Date(date)
  if (isNaN(dateObj.getTime())) return ''

  const defaultOptions = {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  }

  return new Intl.DateTimeFormat(locale, { ...defaultOptions, ...options }).format(dateObj)
}

// Format relative time (e.g., "2 hours ago")
export const formatRelativeTime = (date, locale = 'en-US') => {
  if (!date) return ''

  const dateObj = new Date(date)
  if (isNaN(dateObj.getTime())) return ''

  const now = new Date()
  const diffInSeconds = Math.floor((now - dateObj) / 1000)

  const rtf = new Intl.RelativeTimeFormat(locale, { numeric: 'auto' })

  if (Math.abs(diffInSeconds) < 60) {
    return rtf.format(-diffInSeconds, 'second')
  } else if (Math.abs(diffInSeconds) < 3600) {
    return rtf.format(-Math.floor(diffInSeconds / 60), 'minute')
  } else if (Math.abs(diffInSeconds) < 86400) {
    return rtf.format(-Math.floor(diffInSeconds / 3600), 'hour')
  } else if (Math.abs(diffInSeconds) < 2592000) {
    return rtf.format(-Math.floor(diffInSeconds / 86400), 'day')
  } else if (Math.abs(diffInSeconds) < 31536000) {
    return rtf.format(-Math.floor(diffInSeconds / 2592000), 'month')
  } else {
    return rtf.format(-Math.floor(diffInSeconds / 31536000), 'year')
  }
}

// Format date range
export const formatDateRange = (startDate, endDate, locale = 'en-US') => {
  if (!startDate || !endDate) return ''

  const start = formatDate(startDate, locale)
  const end = formatDate(endDate, locale)

  if (start === end) return start
  return `${start} - ${end}`
}

// Get start of day
export const startOfDay = (date) => {
  const d = new Date(date)
  d.setHours(0, 0, 0, 0)
  return d
}

// Get end of day
export const endOfDay = (date) => {
  const d = new Date(date)
  d.setHours(23, 59, 59, 999)
  return d
}

// Get start of week (Monday)
export const startOfWeek = (date) => {
  const d = new Date(date)
  const day = d.getDay()
  const diff = d.getDate() - day + (day === 0 ? -6 : 1) // Adjust for Sunday
  return new Date(d.setDate(diff))
}

// Get end of week (Sunday)
export const endOfWeek = (date) => {
  const d = startOfWeek(date)
  d.setDate(d.getDate() + 6)
  d.setHours(23, 59, 59, 999)
  return d
}

// Get start of month
export const startOfMonth = (date) => {
  const d = new Date(date)
  d.setDate(1)
  d.setHours(0, 0, 0, 0)
  return d
}

// Get end of month
export const endOfMonth = (date) => {
  const d = new Date(date)
  d.setMonth(d.getMonth() + 1, 0)
  d.setHours(23, 59, 59, 999)
  return d
}

// Check if date is today
export const isToday = (date) => {
  const today = new Date()
  const d = new Date(date)
  return d.toDateString() === today.toDateString()
}

// Check if date is yesterday
export const isYesterday = (date) => {
  const yesterday = new Date()
  yesterday.setDate(yesterday.getDate() - 1)
  const d = new Date(date)
  return d.toDateString() === yesterday.toDateString()
}

// Check if date is this week
export const isThisWeek = (date) => {
  const now = new Date()
  const start = startOfWeek(now)
  const end = endOfWeek(now)
  const d = new Date(date)
  return d >= start && d <= end
}

// Check if date is this month
export const isThisMonth = (date) => {
  const now = new Date()
  const start = startOfMonth(now)
  const end = endOfMonth(now)
  const d = new Date(date)
  return d >= start && d <= end
}

// Get time ago in words
export const timeAgo = (date) => {
  return formatRelativeTime(date)
}

// Add time to date
export const addTime = (date, amount, unit) => {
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