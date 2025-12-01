// Storage composable for localStorage and sessionStorage
import { ref, watch } from 'vue'

export function useStorage(key, defaultValue = null, storage = localStorage) {
  // Get initial value
  const getStoredValue = () => {
    try {
      const item = storage.getItem(key)
      return item ? JSON.parse(item) : defaultValue
    } catch (error) {
      console.warn(`Error reading from ${storage === localStorage ? 'localStorage' : 'sessionStorage'}:`, error)
      return defaultValue
    }
  }

  // Reactive value
  const value = ref(getStoredValue())

  // Watch for changes and update storage
  watch(value, (newValue) => {
    try {
      if (newValue === null || newValue === undefined) {
        storage.removeItem(key)
      } else {
        storage.setItem(key, JSON.stringify(newValue))
      }
    } catch (error) {
      console.warn(`Error writing to ${storage === localStorage ? 'localStorage' : 'sessionStorage'}:`, error)
    }
  }, { deep: true })

  // Set value
  const set = (newValue) => {
    value.value = newValue
  }

  // Get value
  const get = () => value.value

  // Remove value
  const remove = () => {
    value.value = null
  }

  // Clear all storage
  const clear = () => {
    storage.clear()
    value.value = defaultValue
  }

  // Check if value exists
  const exists = () => storage.getItem(key) !== null

  return {
    value,
    set,
    get,
    remove,
    clear,
    exists
  }
}

// Convenience composables for specific storage types
export function useLocalStorage(key, defaultValue = null) {
  return useStorage(key, defaultValue, localStorage)
}

export function useSessionStorage(key, defaultValue = null) {
  return useStorage(key, defaultValue, sessionStorage)
}