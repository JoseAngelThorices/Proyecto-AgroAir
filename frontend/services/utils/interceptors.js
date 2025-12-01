// Axios interceptors for additional functionality

import httpClient from './httpClient'

// Loading state interceptor
let loadingRequests = 0

export const loadingInterceptor = {
  request: (config) => {
    if (!config.hideLoading) {
      loadingRequests++
      // Dispatch loading start action
      // You can integrate with your store here
      if (window.store) {
        window.store.commit('ui/setLoading', true)
      }
    }
    return config
  },

  response: (response) => {
    if (!response.config.hideLoading) {
      loadingRequests--
      if (loadingRequests <= 0) {
        loadingRequests = 0
        // Dispatch loading end action
        if (window.store) {
          window.store.commit('ui/setLoading', false)
        }
      }
    }
    return response
  },

  error: (error) => {
    if (!error.config?.hideLoading) {
      loadingRequests--
      if (loadingRequests <= 0) {
        loadingRequests = 0
        if (window.store) {
          window.store.commit('ui/setLoading', false)
        }
      }
    }
    return Promise.reject(error)
  }
}

// Cache interceptor for GET requests
const cache = new Map()
const CACHE_DURATION = 5 * 60 * 1000 // 5 minutes

export const cacheInterceptor = {
  request: (config) => {
    if (config.method === 'get' && config.useCache !== false) {
      const cacheKey = `${config.method}-${config.url}-${JSON.stringify(config.params)}`
      const cached = cache.get(cacheKey)

      if (cached && (Date.now() - cached.timestamp) < CACHE_DURATION) {
        config.cachedResponse = cached.data
        config.cacheKey = cacheKey
      }
    }
    return config
  },

  response: (response) => {
    if (response.config.method === 'get' && response.config.useCache !== false) {
      const cacheKey = `${response.config.method}-${response.config.url}-${JSON.stringify(response.config.params)}`
      cache.set(cacheKey, {
        data: response.data,
        timestamp: Date.now()
      })
    }
    return response
  }
}

// Retry interceptor for failed requests
export const retryInterceptor = {
  response: (response) => response,

  error: (error) => {
    const config = error.config

    if (!config || !config.retry) return Promise.reject(error)

    config.__retryCount = config.__retryCount || 0

    if (config.__retryCount >= config.retry) {
      return Promise.reject(error)
    }

    config.__retryCount += 1

    // Exponential backoff
    const delay = Math.pow(2, config.__retryCount) * 1000
    return new Promise(resolve => setTimeout(() => resolve(httpClient(config)), delay))
  }
}

// Setup all interceptors
export const setupInterceptors = () => {
  // Loading interceptor
  httpClient.interceptors.request.use(loadingInterceptor.request)
  httpClient.interceptors.response.use(loadingInterceptor.response, loadingInterceptor.error)

  // Cache interceptor
  httpClient.interceptors.request.use(cacheInterceptor.request)
  httpClient.interceptors.response.use(cacheInterceptor.response)

  // Retry interceptor
  httpClient.interceptors.response.use(retryInterceptor.response, retryInterceptor.error)
}

// Clear cache utility
export const clearCache = () => {
  cache.clear()
}

// Get cache size
export const getCacheSize = () => cache.size