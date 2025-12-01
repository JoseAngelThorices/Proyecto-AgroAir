// Storage utilities for localStorage and sessionStorage

const STORAGE_KEYS = {
  USER: 'user',
  TOKEN: 'token',
  THEME: 'theme',
  LANGUAGE: 'language',
  SETTINGS: 'settings',
  PREFERENCES: 'preferences'
}

// Generic storage functions
export const storage = {
  // Get item from localStorage
  get: (key, defaultValue = null) => {
    try {
      const item = localStorage.getItem(key)
      return item ? JSON.parse(item) : defaultValue
    } catch (error) {
      console.warn(`Error getting item from localStorage:`, error)
      return defaultValue
    }
  },

  // Set item in localStorage
  set: (key, value) => {
    try {
      localStorage.setItem(key, JSON.stringify(value))
      return true
    } catch (error) {
      console.warn(`Error setting item in localStorage:`, error)
      return false
    }
  },

  // Remove item from localStorage
  remove: (key) => {
    try {
      localStorage.removeItem(key)
      return true
    } catch (error) {
      console.warn(`Error removing item from localStorage:`, error)
      return false
    }
  },

  // Clear all localStorage
  clear: () => {
    try {
      localStorage.clear()
      return true
    } catch (error) {
      console.warn(`Error clearing localStorage:`, error)
      return false
    }
  },

  // Check if key exists in localStorage
  has: (key) => {
    try {
      return localStorage.getItem(key) !== null
    } catch (error) {
      console.warn(`Error checking localStorage:`, error)
      return false
    }
  }
}

// Session storage functions
export const sessionStorage = {
  // Get item from sessionStorage
  get: (key, defaultValue = null) => {
    try {
      const item = window.sessionStorage.getItem(key)
      return item ? JSON.parse(item) : defaultValue
    } catch (error) {
      console.warn(`Error getting item from sessionStorage:`, error)
      return defaultValue
    }
  },

  // Set item in sessionStorage
  set: (key, value) => {
    try {
      window.sessionStorage.setItem(key, JSON.stringify(value))
      return true
    } catch (error) {
      console.warn(`Error setting item in sessionStorage:`, error)
      return false
    }
  },

  // Remove item from sessionStorage
  remove: (key) => {
    try {
      window.sessionStorage.removeItem(key)
      return true
    } catch (error) {
      console.warn(`Error removing item from sessionStorage:`, error)
      return false
    }
  },

  // Clear all sessionStorage
  clear: () => {
    try {
      window.sessionStorage.clear()
      return true
    } catch (error) {
      console.warn(`Error clearing sessionStorage:`, error)
      return false
    }
  },

  // Check if key exists in sessionStorage
  has: (key) => {
    try {
      return window.sessionStorage.getItem(key) !== null
    } catch (error) {
      console.warn(`Error checking sessionStorage:`, error)
      return false
    }
  }
}

// User-specific storage functions
export const userStorage = {
  // Get user data
  getUser: () => storage.get(STORAGE_KEYS.USER),

  // Set user data
  setUser: (user) => storage.set(STORAGE_KEYS.USER, user),

  // Remove user data
  removeUser: () => storage.remove(STORAGE_KEYS.USER),

  // Check if user is logged in
  isLoggedIn: () => storage.has(STORAGE_KEYS.USER) && storage.has(STORAGE_KEYS.TOKEN)
}

// Token-specific storage functions
export const tokenStorage = {
  // Get token
  getToken: () => storage.get(STORAGE_KEYS.TOKEN),

  // Set token
  setToken: (token) => storage.set(STORAGE_KEYS.TOKEN, token),

  // Remove token
  removeToken: () => storage.remove(STORAGE_KEYS.TOKEN),

  // Check if token exists
  hasToken: () => storage.has(STORAGE_KEYS.TOKEN)
}

// Theme storage functions
export const themeStorage = {
  // Get theme
  getTheme: () => storage.get(STORAGE_KEYS.THEME, 'light'),

  // Set theme
  setTheme: (theme) => storage.set(STORAGE_KEYS.THEME, theme),

  // Remove theme (fallback to default)
  removeTheme: () => storage.remove(STORAGE_KEYS.THEME)
}

// Language storage functions
export const languageStorage = {
  // Get language
  getLanguage: () => storage.get(STORAGE_KEYS.LANGUAGE, 'es'),

  // Set language
  setLanguage: (language) => storage.set(STORAGE_KEYS.LANGUAGE, language),

  // Remove language (fallback to default)
  removeLanguage: () => storage.remove(STORAGE_KEYS.LANGUAGE)
}

// Settings storage functions
export const settingsStorage = {
  // Get settings
  getSettings: () => storage.get(STORAGE_KEYS.SETTINGS, {}),

  // Set settings
  setSettings: (settings) => storage.set(STORAGE_KEYS.SETTINGS, settings),

  // Update specific setting
  updateSetting: (key, value) => {
    const settings = settingsStorage.getSettings()
    settings[key] = value
    return settingsStorage.setSettings(settings)
  },

  // Get specific setting
  getSetting: (key, defaultValue = null) => {
    const settings = settingsStorage.getSettings()
    return settings[key] !== undefined ? settings[key] : defaultValue
  },

  // Remove settings
  removeSettings: () => storage.remove(STORAGE_KEYS.SETTINGS)
}

// Preferences storage functions
export const preferencesStorage = {
  // Get preferences
  getPreferences: () => storage.get(STORAGE_KEYS.PREFERENCES, {}),

  // Set preferences
  setPreferences: (preferences) => storage.set(STORAGE_KEYS.PREFERENCES, preferences),

  // Update specific preference
  updatePreference: (key, value) => {
    const preferences = preferencesStorage.getPreferences()
    preferences[key] = value
    return preferencesStorage.setPreferences(preferences)
  },

  // Get specific preference
  getPreference: (key, defaultValue = null) => {
    const preferences = preferencesStorage.getPreferences()
    return preferences[key] !== undefined ? preferences[key] : defaultValue
  },

  // Remove preferences
  removePreferences: () => storage.remove(STORAGE_KEYS.PREFERENCES)
}

// Cache utilities with expiration
export const cacheStorage = {
  // Set item with expiration
  set: (key, value, ttlMinutes = 60) => {
    const expiration = Date.now() + (ttlMinutes * 60 * 1000)
    const cacheItem = {
      value,
      expiration
    }
    return storage.set(`cache_${key}`, cacheItem)
  },

  // Get item with expiration check
  get: (key, defaultValue = null) => {
    const cacheItem = storage.get(`cache_${key}`)
    if (!cacheItem) return defaultValue

    if (Date.now() > cacheItem.expiration) {
      storage.remove(`cache_${key}`)
      return defaultValue
    }

    return cacheItem.value
  },

  // Remove cached item
  remove: (key) => storage.remove(`cache_${key}`),

  // Clear all cache
  clear: () => {
    const keys = Object.keys(localStorage).filter(key => key.startsWith('cache_'))
    keys.forEach(key => localStorage.removeItem(key))
  },

  // Clean expired cache items
  clean: () => {
    const keys = Object.keys(localStorage).filter(key => key.startsWith('cache_'))
    keys.forEach(key => {
      const cacheItem = storage.get(key)
      if (cacheItem && Date.now() > cacheItem.expiration) {
        storage.remove(key)
      }
    })
  }
}

// Storage size utilities
export const storageSize = {
  // Get localStorage size in bytes
  getLocalStorageSize: () => {
    let total = 0
    for (const key in localStorage) {
      if (localStorage.hasOwnProperty(key)) {
        total += localStorage[key].length + key.length
      }
    }
    return total
  },

  // Get localStorage size in human readable format
  getLocalStorageSizeFormatted: () => {
    const bytes = storageSize.getLocalStorageSize()
    const sizes = ['Bytes', 'KB', 'MB', 'GB']

    if (bytes === 0) return '0 Bytes'

    const i = parseInt(Math.floor(Math.log(bytes) / Math.log(1024)))
    return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i]
  },

  // Check if storage quota is exceeded
  isStorageQuotaExceeded: () => {
    try {
      const testKey = '__storage_test__'
      localStorage.setItem(testKey, 'test')
      localStorage.removeItem(testKey)
      return false
    } catch (e) {
      return true
    }
  }
}

// Export all storage utilities
export {
    STORAGE_KEYS, cacheStorage, languageStorage, preferencesStorage, settingsStorage, storageSize, themeStorage, tokenStorage, userStorage
}
