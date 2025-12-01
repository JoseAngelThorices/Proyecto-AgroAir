// Centralized error handling utilities

export class ApiError extends Error {
  constructor(message, status, data = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.data = data
  }
}

export class ValidationError extends Error {
  constructor(message, fields = {}) {
    super(message)
    this.name = 'ValidationError'
    this.fields = fields
  }
}

export class NetworkError extends Error {
  constructor(message) {
    super(message)
    this.name = 'NetworkError'
  }
}

// Error handler function
export const handleApiError = (error) => {
  if (error.response) {
    // Server responded with error
    const { status, data } = error.response

    switch (status) {
      case 400:
        return new ValidationError(
          data.message || 'Invalid request data',
          data.errors || {}
        )
      case 401:
        return new ApiError('Authentication required', status, data)
      case 403:
        return new ApiError('Access forbidden', status, data)
      case 404:
        return new ApiError('Resource not found', status, data)
      case 422:
        return new ValidationError(
          data.message || 'Validation failed',
          data.errors || {}
        )
      case 500:
        return new ApiError('Internal server error', status, data)
      default:
        return new ApiError(
          data.message || `Request failed with status ${status}`,
          status,
          data
        )
    }
  } else if (error.request) {
    // Network error
    return new NetworkError('Network error - please check your connection')
  } else {
    // Other error
    return new Error(error.message || 'An unexpected error occurred')
  }
}

// Error logging utility
export const logError = (error, context = '') => {
  const errorInfo = {
    message: error.message,
    name: error.name,
    stack: error.stack,
    context,
    timestamp: new Date().toISOString(),
    userAgent: navigator.userAgent,
    url: window.location.href
  }

  // Log to console in development
  if (process.env.NODE_ENV === 'development') {
    console.error('Error logged:', errorInfo)
  }

  // In production, you might want to send this to an error tracking service
  // like Sentry, LogRocket, etc.

  return errorInfo
}

// Global error handler for unhandled errors
export const setupGlobalErrorHandler = () => {
  window.addEventListener('unhandledrejection', (event) => {
    logError(event.reason, 'unhandledrejection')
    event.preventDefault()
  })

  window.addEventListener('error', (event) => {
    logError(event.error, 'global error')
  })
}