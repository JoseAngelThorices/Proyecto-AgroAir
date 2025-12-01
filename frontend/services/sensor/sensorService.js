import DataService from '../../services/data'

export class SensorService {
  /**
   * Solicita datos de sensores normales
   * @param {string} farmlandCode - Código de la finca
   * @param {object} dataPost - Datos de la petición
   * @returns {Promise} Respuesta de la API
   */
  static async requestSensorData(farmlandCode, dataPost) {
    return DataService.requestSensorData(farmlandCode, dataPost)
  }

  /** 
   * Solicita datos de sensores completos (solo staff)
   * @param {string} farmlandCode - Código de la finca
   * @param {object} dataPost - Datos de la petición
   * @returns {Promise} Respuesta de la API
   */
  static async requestSensorDataFull(farmlandCode, dataPost) {
    return DataService.requestSensorDataFull(farmlandCode, dataPost)
  }

  /**
   * Solicita datos de nodos
   * @param {string} farmlandCode - Código de la finca
   * @returns {Promise} Respuesta de la API
   */
  static async requestNodes(farmlandCode) {
    return DataService.requestNodes(farmlandCode)
  }

  /**
   * Valida la estructura de los datos de respuesta
   * @param {object} response - Respuesta de la API
   * @returns {boolean} True si es válida
   */
  static validateResponse(response) {
    return response &&
           response.data &&
           Array.isArray(response.data.measures)
  }

  /**
   * Extrae measures de la respuesta
   * @param {object} response - Respuesta de la API
   * @returns {Array} Array de measures
   */
  static extractMeasures(response) {
    if (!this.validateResponse(response)) {
      return []
    }
    return response.data.measures || []
  }

  /**
   * Verifica si la respuesta tiene datos
   * @param {object} response - Respuesta de la API
   * @returns {boolean} True si tiene datos
   */
  static hasData(response) {
    const measures = this.extractMeasures(response)
    return measures.length > 0
  }
}

export default SensorService