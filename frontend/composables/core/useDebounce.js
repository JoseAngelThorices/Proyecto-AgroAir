// Debounce composable
import { ref, watch } from 'vue'

export function useDebounce(value, delay = 300) {
  const debouncedValue = ref(value)

  let timeoutId = null

  watch(value, (newValue) => {
    clearTimeout(timeoutId)
    timeoutId = setTimeout(() => {
      debouncedValue.value = newValue
    }, delay)
  })

  // Cleanup on unmount
  const cleanup = () => {
    if (timeoutId) {
      clearTimeout(timeoutId)
    }
  }

  // Expose cleanup function
  return {
    debouncedValue,
    cleanup
  }
}

// Debounced function composable
export function useDebounceFn(fn, delay = 300) {
  let timeoutId = null

  const debouncedFn = (...args) => {
    clearTimeout(timeoutId)
    timeoutId = setTimeout(() => {
      fn.apply(this, args)
    }, delay)
  }

  const cancel = () => {
    if (timeoutId) {
      clearTimeout(timeoutId)
    }
  }

  const flush = () => {
    if (timeoutId) {
      clearTimeout(timeoutId)
      fn.apply(this)
    }
  }

  return {
    debouncedFn,
    cancel,
    flush
  }
}