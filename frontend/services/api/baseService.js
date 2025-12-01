// Base service class for API services
import httpClient from '../utils/httpClient'

class BaseService {
  constructor(endpoint) {
    this.endpoint = endpoint
  }

  // GET all items
  async getAll(params = {}) {
    const response = await httpClient.get(this.endpoint, { params })
    return response.data
  }

  // GET single item by ID
  async getById(id) {
    const response = await httpClient.get(`${this.endpoint}/${id}`)
    return response.data
  }

  // POST create new item
  async create(data) {
    const response = await httpClient.post(this.endpoint, data)
    return response.data
  }

  // PUT update item
  async update(id, data) {
    const response = await httpClient.put(`${this.endpoint}/${id}`, data)
    return response.data
  }

  // PATCH partial update item
  async patch(id, data) {
    const response = await httpClient.patch(`${this.endpoint}/${id}`, data)
    return response.data
  }

  // DELETE item
  async delete(id) {
    const response = await httpClient.delete(`${this.endpoint}/${id}`)
    return response.data
  }

  // Custom query
  async query(queryParams = {}) {
    const response = await httpClient.get(this.endpoint, {
      params: queryParams
    })
    return response.data
  }
}

export default BaseService