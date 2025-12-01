// Generic API composable
import { reactive } from 'vue'
import { prepareApiRequest, transformApiResponse } from '../services/utils/apiTransforms'
import { handleApiError } from '../services/utils/errorHandler'
import httpClient from '../services/utils/httpClient'

export function useApi(endpoint, options = {}) {
  const {
    transformResponse = true,
    transformRequest = true,
    dateFields = ['created_at', 'updated_at', 'timestamp']
  } = options

  // Reactive state
  const state = reactive({
    data: null,
    loading: false,
    error: null
  })

  // Actions
  const execute = async (method, url = '', data = null, config = {}) => {
    state.loading = true
    state.error = null

    try {
      // Prepare request data
      let requestData = data
      if (transformRequest && data && typeof data === 'object') {
        requestData = prepareApiRequest(data, { dateFields })
      }

      // Make request
      const response = await httpClient.request({
        method,
        url: `${endpoint}${url}`,
        data: requestData,
        ...config
      })

      // Transform response
      let responseData = response.data
      if (transformResponse) {
        responseData = transformApiResponse(response, { dateFields }).data
      }

      state.data = responseData
      return responseData

    } catch (error) {
      state.error = handleApiError(error)
      throw state.error
    } finally {
      state.loading = false
    }
  }

  // Convenience methods
  const get = (url = '', config = {}) => execute('get', url, null, config)
  const post = (url = '', data = null, config = {}) => execute('post', url, data, config)
  const put = (url = '', data = null, config = {}) => execute('put', url, data, config)
  const patch = (url = '', data = null, config = {}) => execute('patch', url, data, config)
  const del = (url = '', config = {}) => execute('delete', url, null, config)

  // Reset state
  const reset = () => {
    state.data = null
    state.loading = false
    state.error = null
  }

  return {
    // State
    data: readonly(state).data,
    loading: readonly(state).loading,
    error: readonly(state).error,

    // Actions
    execute,
    get,
    post,
    put,
    patch,
    delete: del,
    reset
  }
}