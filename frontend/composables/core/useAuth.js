// Authentication composable
import { computed, readonly, ref } from 'vue'
import { useRouter } from 'vue-router'
import { handleApiError } from '../services/utils/errorHandler'
import httpClient from '../services/utils/httpClient'

const user = ref(null)
const token = ref(localStorage.getItem('auth_token'))
const isAuthenticated = computed(() => !!token.value && !!user.value)

export function useAuth() {
  const router = useRouter()

  // Login function
  const login = async (credentials) => {
    try {
      const response = await httpClient.post('/auth/login', credentials)
      const { token: authToken, user: userData } = response.data

      // Store token and user
      token.value = authToken
      user.value = userData

      // Save to localStorage
      localStorage.setItem('auth_token', authToken)
      localStorage.setItem('user', JSON.stringify(userData))

      // Set authorization header for future requests
      httpClient.defaults.headers.common['Authorization'] = `Bearer ${authToken}`

      return { success: true }

    } catch (error) {
      const apiError = handleApiError(error)
      return { success: false, error: apiError }
    }
  }

  // Logout function
  const logout = () => {
    // Clear local state
    token.value = null
    user.value = null

    // Clear localStorage
    localStorage.removeItem('auth_token')
    localStorage.removeItem('user')

    // Remove authorization header
    delete httpClient.defaults.headers.common['Authorization']

    // Redirect to login
    router.push('/login')
  }

  // Check if user has permission
  const hasPermission = (permission) => {
    if (!user.value || !user.value.permissions) return false
    return user.value.permissions.includes(permission)
  }

  // Check if user has role
  const hasRole = (role) => {
    if (!user.value || !user.value.role) return false
    return user.value.role === role
  }

  // Initialize auth state from localStorage
  const initializeAuth = () => {
    const storedToken = localStorage.getItem('auth_token')
    const storedUser = localStorage.getItem('user')

    if (storedToken && storedUser) {
      try {
        token.value = storedToken
        user.value = JSON.parse(storedUser)
        httpClient.defaults.headers.common['Authorization'] = `Bearer ${storedToken}`
      } catch (error) {
        // Invalid stored data, clear it
        logout()
      }
    }
  }

  // Refresh token
  const refreshToken = async () => {
    try {
      const response = await httpClient.post('/auth/refresh')
      const { token: newToken } = response.data

      token.value = newToken
      localStorage.setItem('auth_token', newToken)
      httpClient.defaults.headers.common['Authorization'] = `Bearer ${newToken}`

      return { success: true }

    } catch (error) {
      logout() // Token refresh failed, logout user
      return { success: false, error: handleApiError(error) }
    }
  }

  return {
    // State
    user: readonly(user),
    token: readonly(token),
    isAuthenticated,

    // Actions
    login,
    logout,
    hasPermission,
    hasRole,
    initializeAuth,
    refreshToken
  }
}