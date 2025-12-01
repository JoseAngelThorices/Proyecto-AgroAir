// Date calculation utilities

// Calculate difference between two dates
export const dateDiff = (date1, date2, unit = 'days') => {
  if (!date1 || !date2) return null

  const d1 = new Date(date1)
  const d2 = new Date(date2)

  if (isNaN(d1.getTime()) || isNaN(d2.getTime())) return null

  const diffMs = Math.abs(d2 - d1)

  switch (unit) {
    case 'milliseconds':
    case 'ms':
      return diffMs
    case 'seconds':
    case 's':
      return Math.floor(diffMs / 1000)
    case 'minutes':
    case 'm':
      return Math.floor(diffMs / (1000 * 60))
    case 'hours':
    case 'h':
      return Math.floor(diffMs / (1000 * 60 * 60))
    case 'days':
    case 'd':
      return Math.floor(diffMs / (1000 * 60 * 60 * 24))
    case 'weeks':
    case 'w':
      return Math.floor(diffMs / (1000 * 60 * 60 * 24 * 7))
    case 'months':
    case 'M':
      return Math.floor(diffMs / (1000 * 60 * 60 * 24 * 30.44)) // Average month
    case 'years':
    case 'y':
      return Math.floor(diffMs / (1000 * 60 * 60 * 24 * 365.25)) // Account for leap years
    default:
      return diffMs
  }
}

// Calculate age from birth date
export const calculateAge = (birthDate) => {
  if (!birthDate) return null

  const birth = new Date(birthDate)
  const today = new Date()

  if (isNaN(birth.getTime())) return null

  let age = today.getFullYear() - birth.getFullYear()
  const monthDiff = today.getMonth() - birth.getMonth()

  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
    age--
  }

  return age
}

// Calculate days until date
export const daysUntil = (targetDate) => {
  if (!targetDate) return null

  const target = new Date(targetDate)
  const now = new Date()

  if (isNaN(target.getTime())) return null

  const diffMs = target - now
  return Math.ceil(diffMs / (1000 * 60 * 60 * 24))
}

// Calculate days since date
export const daysSince = (pastDate) => {
  if (!pastDate) return null

  const past = new Date(pastDate)
  const now = new Date()

  if (isNaN(past.getTime())) return null

  const diffMs = now - past
  return Math.floor(diffMs / (1000 * 60 * 60 * 24))
}

// Check if date is between two dates
export const isDateBetween = (date, startDate, endDate, inclusive = true) => {
  if (!date || !startDate || !endDate) return false

  const d = new Date(date)
  const start = new Date(startDate)
  const end = new Date(endDate)

  if (isNaN(d.getTime()) || isNaN(start.getTime()) || isNaN(end.getTime())) return false

  if (inclusive) {
    return d >= start && d <= end
  } else {
    return d > start && d < end
  }
}

// Check if date is within range
export const isDateInRange = (date, rangeStart, rangeEnd) => {
  return isDateBetween(date, rangeStart, rangeEnd, true)
}

// Get business days between two dates
export const getBusinessDays = (startDate, endDate) => {
  if (!startDate || !endDate) return 0

  const start = new Date(startDate)
  const end = new Date(endDate)

  if (isNaN(start.getTime()) || isNaN(end.getTime())) return 0

  let businessDays = 0
  const currentDate = new Date(start)

  while (currentDate <= end) {
    const dayOfWeek = currentDate.getDay()
    if (dayOfWeek !== 0 && dayOfWeek !== 6) { // Not Sunday (0) or Saturday (6)
      businessDays++
    }
    currentDate.setDate(currentDate.getDate() + 1)
  }

  return businessDays
}

// Get next business day
export const getNextBusinessDay = (date) => {
  if (!date) return null

  const d = new Date(date)
  if (isNaN(d.getTime())) return null

  d.setDate(d.getDate() + 1) // Start from next day

  while (d.getDay() === 0 || d.getDay() === 6) { // Skip weekends
    d.setDate(d.getDate() + 1)
  }

  return d
}

// Get previous business day
export const getPreviousBusinessDay = (date) => {
  if (!date) return null

  const d = new Date(date)
  if (isNaN(d.getTime())) return null

  d.setDate(d.getDate() - 1) // Start from previous day

  while (d.getDay() === 0 || d.getDay() === 6) { // Skip weekends
    d.setDate(d.getDate() - 1)
  }

  return d
}

// Calculate working hours between two dates
export const calculateWorkingHours = (startDate, endDate, workHoursPerDay = 8) => {
  if (!startDate || !endDate) return 0

  const start = new Date(startDate)
  const end = new Date(endDate)

  if (isNaN(start.getTime()) || isNaN(end.getTime())) return 0

  const businessDays = getBusinessDays(start, end)
  return businessDays * workHoursPerDay
}

// Get quarter of the year
export const getQuarter = (date) => {
  if (!date) return null

  const d = new Date(date)
  if (isNaN(d.getTime())) return null

  const month = d.getMonth() + 1
  return Math.ceil(month / 3)
}

// Get start of quarter
export const getStartOfQuarter = (date) => {
  if (!date) return null

  const d = new Date(date)
  if (isNaN(d.getTime())) return null

  const quarter = getQuarter(d)
  const startMonth = (quarter - 1) * 3

  return new Date(d.getFullYear(), startMonth, 1)
}

// Get end of quarter
export const getEndOfQuarter = (date) => {
  if (!date) return null

  const d = new Date(date)
  if (isNaN(d.getTime())) return null

  const quarter = getQuarter(d)
  const endMonth = quarter * 3

  return new Date(d.getFullYear(), endMonth, 0)
}

// Check if year is leap year
export const isLeapYear = (year) => {
  if (!year) return false

  const y = typeof year === 'string' ? parseInt(year) : year
  return (y % 4 === 0 && y % 100 !== 0) || (y % 400 === 0)
}

// Get days in month
export const getDaysInMonth = (year, month) => {
  if (!year || !month) return 0

  const y = typeof year === 'string' ? parseInt(year) : year
  const m = typeof month === 'string' ? parseInt(month) : month

  return new Date(y, m, 0).getDate()
}

// Get days in year
export const getDaysInYear = (year) => {
  if (!year) return 0

  const y = typeof year === 'string' ? parseInt(year) : year
  return isLeapYear(y) ? 366 : 365
}

// Calculate percentage of year passed
export const getYearProgress = (date) => {
  if (!date) return 0

  const d = new Date(date)
  if (isNaN(d.getTime())) return 0

  const startOfYear = new Date(d.getFullYear(), 0, 1)
  const endOfYear = new Date(d.getFullYear() + 1, 0, 1)
  const totalDays = getDaysInYear(d.getFullYear())
  const daysPassed = dateDiff(startOfYear, d, 'days')

  return Math.round((daysPassed / totalDays) * 100)
}