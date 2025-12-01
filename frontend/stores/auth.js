import { defineStore } from 'pinia'
import settings from '../globals'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    isAuthenticated: !!localStorage.getItem(settings.JWT_STORAGE_NAME),
    jwtToken: localStorage.getItem(settings.JWT_STORAGE_NAME),
    user: JSON.parse(localStorage.getItem('user') || 'null')
  }),

  getters: {
    isStaff: (state) => state.user?.is_staff || false
  },

  actions: {
    storeToken(newToken) {
      localStorage.setItem(settings.JWT_STORAGE_NAME, newToken)
      this.jwtToken = newToken
      this.isAuthenticated = !!newToken
    },

    storeUser(userData) {
      localStorage.setItem('user', JSON.stringify(userData))
      this.user = userData
    },

    forgetToken() {
      localStorage.removeItem(settings.JWT_STORAGE_NAME)
      localStorage.removeItem('user')
      this.jwtToken = null
      this.user = null
      this.isAuthenticated = false
    }
  }
})