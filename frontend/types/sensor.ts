// Sensor-related TypeScript types

export interface Sensor {
  id: string
  name: string
  type: SensorType
  model: string
  serial_number: string
  farmland_id: string
  zone_id?: string
  location: SensorLocation
  installation_date: Date
  last_reading?: Date
  status: SensorStatus
  battery_level?: number
  firmware_version: string
  calibration_date?: Date
  maintenance_schedule?: MaintenanceSchedule
  configuration: SensorConfiguration
  alerts: SensorAlert[]
  readings: SensorReading[]
}

export interface SensorLocation {
  latitude: number
  longitude: number
  elevation?: number // meters above sea level
  depth?: number // meters below surface (for soil sensors)
  orientation?: SensorOrientation
  description?: string
}

export enum SensorOrientation {
  NORTH = 'north',
  SOUTH = 'south',
  EAST = 'east',
  WEST = 'west',
  HORIZONTAL = 'horizontal',
  VERTICAL = 'vertical'
}

export enum SensorType {
  TEMPERATURE = 'temperature',
  HUMIDITY = 'humidity',
  SOIL_MOISTURE = 'soil_moisture',
  SOIL_PH = 'soil_ph',
  SOIL_EC = 'soil_ec',
  RAINFALL = 'rainfall',
  WIND_SPEED = 'wind_speed',
  WIND_DIRECTION = 'wind_direction',
  SOLAR_RADIATION = 'solar_radiation',
  ATMOSPHERIC_PRESSURE = 'atmospheric_pressure',
  LEAF_WETNESS = 'leaf_wetness',
  SOIL_TEMPERATURE = 'soil_temperature',
  LIGHT_INTENSITY = 'light_intensity',
  CO2 = 'co2',
  O2 = 'o2',
  NITROGEN = 'nitrogen',
  PHOSPHORUS = 'phosphorus',
  POTASSIUM = 'potassium',
  CALCIUM = 'calcium',
  MAGNESIUM = 'magnesium',
  SULFUR = 'sulfur',
  IRON = 'iron',
  MANGANESE = 'manganese',
  ZINC = 'zinc',
  COPPER = 'copper',
  BORON = 'boron',
  CHLORINE = 'chlorine'
}

export enum SensorStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  MAINTENANCE = 'maintenance',
  ERROR = 'error',
  OFFLINE = 'offline',
  CALIBRATION_NEEDED = 'calibration_needed',
  BATTERY_LOW = 'battery_low'
}

export interface SensorConfiguration {
  sampling_interval: number // minutes
  transmission_interval: number // minutes
  alert_thresholds: SensorThresholds
  calibration_settings?: CalibrationSettings
  power_settings?: PowerSettings
  communication_settings: CommunicationSettings
}

export interface SensorThresholds {
  [SensorType.TEMPERATURE]?: {
    min: number
    max: number
    warning_min: number
    warning_max: number
    critical_min: number
    critical_max: number
  }
  [SensorType.HUMIDITY]?: {
    min: number
    max: number
    warning_min: number
    warning_max: number
    critical_min: number
    critical_max: number
  }
  [SensorType.SOIL_MOISTURE]?: {
    min: number
    max: number
    warning_min: number
    warning_max: number
    critical_min: number
    critical_max: number
  }
  [SensorType.SOIL_PH]?: {
    min: number
    max: number
    warning_min: number
    warning_max: number
    critical_min: number
    critical_max: number
  }
  // Add other sensor types as needed
}

export interface CalibrationSettings {
  last_calibration: Date
  calibration_interval_days: number
  calibration_method: string
  calibration_coefficients: Record<string, number>
  accuracy_tolerance: number
}

export interface PowerSettings {
  battery_type: string
  battery_capacity_mah: number
  solar_panel_watts?: number
  power_consumption_ma: number
  sleep_mode_enabled: boolean
  low_power_threshold: number
}

export interface CommunicationSettings {
  protocol: CommunicationProtocol
  frequency_mhz: number
  transmission_power_db: number
  encryption_enabled: boolean
  gateway_id?: string
  network_id?: string
}

export enum CommunicationProtocol {
  LORA = 'lora',
  WIFI = 'wifi',
  GSM = 'gsm',
  BLUETOOTH = 'bluetooth',
  ZIGBEE = 'zigbee',
  NB_IOT = 'nb_iot'
}

export interface MaintenanceSchedule {
  last_maintenance: Date
  next_maintenance: Date
  maintenance_interval_days: number
  maintenance_type: MaintenanceType
  maintenance_notes?: string
}

export enum MaintenanceType {
  ROUTINE = 'routine',
  CALIBRATION = 'calibration',
  REPAIR = 'repair',
  REPLACEMENT = 'replacement',
  UPGRADE = 'upgrade'
}

export interface SensorReading {
  id: string
  sensor_id: string
  timestamp: Date
  value: number
  unit: string
  quality: ReadingQuality
  raw_value?: number
  processed_value?: number
  metadata?: Record<string, any>
}

export enum ReadingQuality {
  EXCELLENT = 'excellent',
  GOOD = 'good',
  FAIR = 'fair',
  POOR = 'poor',
  INVALID = 'invalid'
}

export interface SensorAlert {
  id: string
  sensor_id: string
  type: AlertType
  severity: AlertSeverity
  message: string
  value?: number
  threshold?: number
  timestamp: Date
  acknowledged: boolean
  acknowledged_by?: string
  acknowledged_at?: Date
  resolved: boolean
  resolved_at?: Date
}

export enum AlertType {
  THRESHOLD_EXCEEDED = 'threshold_exceeded',
  SENSOR_OFFLINE = 'sensor_offline',
  BATTERY_LOW = 'battery_low',
  CALIBRATION_DUE = 'calibration_due',
  MAINTENANCE_DUE = 'maintenance_due',
  COMMUNICATION_ERROR = 'communication_error',
  POWER_FAILURE = 'power_failure',
  HARDWARE_ERROR = 'hardware_error'
}

export enum AlertSeverity {
  LOW = 'low',
  MEDIUM = 'medium',
  HIGH = 'high',
  CRITICAL = 'critical'
}

// API response types
export interface SensorListResponse {
  sensors: Sensor[]
  total: number
  page: number
  limit: number
}

export interface SensorCreateRequest {
  name: string
  type: SensorType
  model: string
  serial_number: string
  farmland_id: string
  zone_id?: string
  location: SensorLocation
  configuration?: Partial<SensorConfiguration>
}

export interface SensorUpdateRequest extends Partial<SensorCreateRequest> {
  status?: SensorStatus
  calibration_date?: Date
  maintenance_schedule?: MaintenanceSchedule
}

export interface SensorReadingRequest {
  sensor_id: string
  start_date?: Date
  end_date?: Date
  limit?: number
  offset?: number
}

export interface SensorReadingResponse {
  readings: SensorReading[]
  total: number
  sensor: Sensor
  period: {
    start: Date
    end: Date
  }
}

// Form types
export interface SensorFormData {
  name: string
  type: SensorType
  model: string
  serial_number: string
  farmland_id: string
  zone_id?: string
  latitude: number
  longitude: number
  elevation?: number
  depth?: number
  orientation?: SensorOrientation
  description?: string
  sampling_interval: number
  transmission_interval: number
}

// Validation types
export interface SensorValidationErrors {
  name?: string
  type?: string
  model?: string
  serial_number?: string
  farmland_id?: string
  location?: {
    latitude?: string
    longitude?: string
  }
  configuration?: {
    sampling_interval?: string
    transmission_interval?: string
  }
}

// Bulk operations types
export interface SensorBulkOperation {
  sensor_ids: string[]
  operation: BulkOperationType
  parameters?: Record<string, any>
}

export enum BulkOperationType {
  UPDATE_CONFIGURATION = 'update_configuration',
  CALIBRATE = 'calibrate',
  MAINTAIN = 'maintain',
  ACTIVATE = 'activate',
  DEACTIVATE = 'deactivate',
  DELETE = 'delete'
}

// Statistics types
export interface SensorStatistics {
  sensor_id: string
  period: {
    start: Date
    end: Date
  }
  total_readings: number
  valid_readings: number
  invalid_readings: number
  average_value: number
  min_value: number
  max_value: number
  standard_deviation: number
  data_quality_percentage: number
  uptime_percentage: number
  alerts_count: {
    [AlertSeverity.LOW]: number
    [AlertSeverity.MEDIUM]: number
    [AlertSeverity.HIGH]: number
    [AlertSeverity.CRITICAL]: number
  }
}

// Export types
export interface SensorExportOptions {
  format: 'json' | 'csv' | 'xml'
  include_readings: boolean
  include_alerts: boolean
  include_configuration: boolean
  date_range?: {
    start: Date
    end: Date
  }
  sensor_ids?: string[]
}

// Real-time types
export interface SensorRealTimeData {
  sensor_id: string
  timestamp: Date
  readings: {
    [key: string]: {
      value: number
      unit: string
      quality: ReadingQuality
    }
  }
  status: SensorStatus
  battery_level?: number
  signal_strength?: number
}

// WebSocket types
export interface SensorWebSocketMessage {
  type: 'reading' | 'alert' | 'status' | 'configuration'
  sensor_id: string
  data: SensorRealTimeData | SensorAlert | SensorStatus | SensorConfiguration
  timestamp: Date
}