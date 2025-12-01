// Farmland-related TypeScript types

export interface Farmland {
  id: string
  name: string
  description?: string
  area: number // in hectares
  location: Location
  soil_type: SoilType
  crop_type?: CropType
  irrigation_system?: IrrigationSystem
  sensors: Sensor[]
  status: FarmlandStatus
  created_at: Date
  updated_at: Date
  owner_id: string
  boundaries?: GeoJSON.Polygon
  elevation?: number // in meters
  slope?: number // in degrees
  aspect?: number // in degrees (0-360)
  soil_analysis?: SoilAnalysis
  weather_station_id?: string
}

export interface Location {
  latitude: number
  longitude: number
  address?: string
  city?: string
  region?: string
  country: string
  postal_code?: string
}

export interface SoilType {
  id: string
  name: string
  texture: SoilTexture
  ph_range: { min: number; max: number }
  drainage: SoilDrainage
  fertility: SoilFertility
  organic_matter: number // percentage
}

export enum SoilTexture {
  SAND = 'sand',
  LOAMY_SAND = 'loamy_sand',
  SANDY_LOAM = 'sandy_loam',
  LOAM = 'loam',
  SILT_LOAM = 'silt_loam',
  SILT = 'silt',
  SANDY_CLAY_LOAM = 'sandy_clay_loam',
  CLAY_LOAM = 'clay_loam',
  SILTY_CLAY_LOAM = 'silty_clay_loam',
  SANDY_CLAY = 'sandy_clay',
  SILTY_CLAY = 'silty_clay',
  CLAY = 'clay'
}

export enum SoilDrainage {
  EXCESSIVE = 'excessive',
  WELL_DRAINED = 'well_drained',
  MODERATELY_WELL_DRAINED = 'moderately_well_drained',
  SOMEWHAT_POORLY_DRAINED = 'somewhat_poorly_drained',
  POORLY_DRAINED = 'poorly_drained',
  VERY_POORLY_DRAINED = 'very_poorly_drained'
}

export enum SoilFertility {
  VERY_LOW = 'very_low',
  LOW = 'low',
  MODERATE = 'moderate',
  HIGH = 'high',
  VERY_HIGH = 'very_high'
}

export interface CropType {
  id: string
  name: string
  scientific_name?: string
  category: CropCategory
  growing_season: GrowingSeason
  water_requirements: WaterRequirements
  nutrient_requirements: NutrientRequirements
  optimal_conditions: OptimalConditions
}

export enum CropCategory {
  CEREALS = 'cereals',
  LEGUMES = 'legumes',
  VEGETABLES = 'vegetables',
  FRUITS = 'fruits',
  NUTS = 'nuts',
  OILSEEDS = 'oilseeds',
  FIBERS = 'fibers',
  FORAGES = 'forages',
  SPICES = 'spices',
  BEVERAGES = 'beverages'
}

export interface GrowingSeason {
  start_month: number // 1-12
  end_month: number // 1-12
  duration_days: number
  optimal_planting_window: { start: Date; end: Date }
}

export interface WaterRequirements {
  daily_min: number // mm/day
  daily_max: number // mm/day
  seasonal_total: number // mm/season
  irrigation_frequency: IrrigationFrequency
}

export enum IrrigationFrequency {
  DAILY = 'daily',
  EVERY_OTHER_DAY = 'every_other_day',
  WEEKLY = 'weekly',
  BIWEEKLY = 'biweekly',
  MONTHLY = 'monthly'
}

export interface NutrientRequirements {
  nitrogen: { min: number; max: number; unit: string } // kg/ha
  phosphorus: { min: number; max: number; unit: string } // kg/ha
  potassium: { min: number; max: number; unit: string } // kg/ha
  calcium?: { min: number; max: number; unit: string } // kg/ha
  magnesium?: { min: number; max: number; unit: string } // kg/ha
  sulfur?: { min: number; max: number; unit: string } // kg/ha
}

export interface OptimalConditions {
  temperature: { min: number; max: number; unit: string }
  humidity: { min: number; max: number; unit: string }
  soil_ph: { min: number; max: number }
  sunlight_hours: { min: number; max: number }
}

export interface IrrigationSystem {
  id: string
  type: IrrigationType
  capacity: number // liters/hour
  coverage_area: number // hectares
  efficiency: number // percentage
  installation_date: Date
  last_maintenance?: Date
  status: IrrigationStatus
}

export enum IrrigationType {
  SPRINKLER = 'sprinkler',
  DRIP = 'drip',
  FLOOD = 'flood',
  FURROW = 'furrow',
  CENTER_PIVOT = 'center_pivot',
  SUBSURFACE = 'subsurface'
}

export enum IrrigationStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  MAINTENANCE = 'maintenance',
  ERROR = 'error'
}

export interface Sensor {
  id: string
  type: string
  location: Location
  installation_date: Date
  last_reading?: Date
  status: SensorStatus
  calibration_date?: Date
  battery_level?: number
  firmware_version?: string
}

export enum SensorStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  MAINTENANCE = 'maintenance',
  ERROR = 'error',
  OFFLINE = 'offline'
}

export enum FarmlandStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  PLANTING = 'planting',
  GROWING = 'growing',
  HARVESTING = 'harvesting',
  FALLOW = 'fallow',
  MAINTENANCE = 'maintenance'
}

export interface SoilAnalysis {
  id: string
  farmland_id: string
  analysis_date: Date
  ph: number
  electrical_conductivity: number // dS/m
  organic_matter: number // percentage
  nutrients: {
    nitrogen: number // mg/kg
    phosphorus: number // mg/kg
    potassium: number // mg/kg
    calcium: number // mg/kg
    magnesium: number // mg/kg
    sulfur: number // mg/kg
    iron: number // mg/kg
    manganese: number // mg/kg
    zinc: number // mg/kg
    copper: number // mg/kg
    boron: number // mg/kg
    chlorine: number // mg/kg
  }
  texture_analysis?: {
    sand: number // percentage
    silt: number // percentage
    clay: number // percentage
  }
  micronutrients?: {
    molybdenum?: number
    cobalt?: number
    selenium?: number
  }
  contaminants?: {
    heavy_metals?: {
      lead?: number
      cadmium?: number
      mercury?: number
      arsenic?: number
    }
    pesticides?: string[]
    salinity?: number
  }
  recommendations?: SoilRecommendations
}

export interface SoilRecommendations {
  ph_adjustment?: {
    target_ph: number
    amendment_type: string
    amount: number // kg/ha
  }
  fertilization?: {
    nitrogen: number // kg/ha
    phosphorus: number // kg/ha
    potassium: number // kg/ha
    timing: string[]
  }
  amendments?: {
    organic_matter: {
      type: string
      amount: number // tons/ha
    }
    lime?: {
      amount: number // kg/ha
      timing: string
    }
  }
  irrigation_adjustments?: string[]
  crop_rotation?: string[]
}

// API response types
export interface FarmlandListResponse {
  farmlands: Farmland[]
  total: number
  page: number
  limit: number
}

export interface FarmlandCreateRequest {
  name: string
  description?: string
  area: number
  location: Location
  soil_type_id: string
  boundaries?: GeoJSON.Polygon
  elevation?: number
  slope?: number
  aspect?: number
}

export interface FarmlandUpdateRequest extends Partial<FarmlandCreateRequest> {
  status?: FarmlandStatus
  crop_type_id?: string
  irrigation_system_id?: string
}

// Form types
export interface FarmlandFormData {
  name: string
  description: string
  area: number
  latitude: number
  longitude: number
  address: string
  city: string
  region: string
  country: string
  postal_code: string
  soil_type_id: string
  crop_type_id?: string
  irrigation_system_id?: string
  boundaries?: GeoJSON.Polygon
  elevation?: number
  slope?: number
  aspect?: number
}

// Validation types
export interface FarmlandValidationErrors {
  name?: string
  area?: string
  location?: {
    latitude?: string
    longitude?: string
    address?: string
  }
  boundaries?: string
}

// Export types
export interface FarmlandExportOptions {
  format: 'json' | 'csv' | 'geojson' | 'shapefile'
  include_sensors: boolean
  include_soil_analysis: boolean
  include_boundaries: boolean
  date_range?: {
    start: Date
    end: Date
  }
}