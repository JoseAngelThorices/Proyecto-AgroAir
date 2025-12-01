// Throttle composable
import { ref } from 'vue'

export function useThrottle(fn, delay = 300) {
  const throttledFn = ref(null)
  let lastExecution = 0

  const executeThrottled = (...args) => {
    const now = Date.now()

    if (now - lastExecution >= delay) {
      lastExecution = now
      return fn.apply(this, args)
    }
  }

  throttledFn.value = executeThrottled

  return throttledFn
}

// Throttled value composable
export function useThrottleValue(value, delay = 300) {
  const throttledValue = ref(value)
  let lastUpdate = 0

  const updateThrottled = (newValue) => {
    const now = Date.now()

    if (now - lastUpdate >= delay) {
      lastUpdate = now
      throttledValue.value = newValue
    }
  }

  // Watch the input value and throttle updates
  watch(value, updateThrottled)

  return throttledValue
}