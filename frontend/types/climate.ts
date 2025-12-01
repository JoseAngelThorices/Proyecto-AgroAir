// TypeScript types for climate data
export interface ClimateData {
  id: string
  location: {
    latitude: number
    longitude: number
  }
  timestamp: Date
  temperature: number
  humidity: number
  precipitation: number
  windSpeed: number
  windDirection: number
  solarRadiation: number
}

export interface WeatherForecast {
  location: {
    latitude: number
    longitude: number
  }
  forecasts: ClimateData[]
}