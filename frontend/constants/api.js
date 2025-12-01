// API configuration constants
export default {
  BASE_URL: process.env.VUE_APP_API_BASE_URL || 'http://localhost:8000/api',
  TIMEOUT: 30000,
  RETRY_ATTEMPTS: 3,
  ENDPOINTS: {
    FARMLANDS: '/farmlands',
    SENSORS: '/sensors',
    INDICATORS: '/indicators',
    REPORTS: '/reports',
    AUTH: '/auth',
    CLIMATE: '/climate',
    GROUPS: '/groups',
    ZONES: '/zones',
    USERS: '/users'
  }
}