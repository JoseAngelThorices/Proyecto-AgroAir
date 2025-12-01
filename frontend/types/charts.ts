// TypeScript types for chart configurations
export interface ChartConfig {
  type: ChartType
  title?: string
  xAxis?: AxisConfig
  yAxis?: AxisConfig
  series: SeriesConfig[]
  options?: any
}

export interface AxisConfig {
  type: 'category' | 'value' | 'time'
  name?: string
  data?: any[]
}

export interface SeriesConfig {
  name: string
  type: ChartType
  data: any[]
  options?: any
}

export type ChartType = 'line' | 'bar' | 'pie' | 'gauge' | 'scatter' | 'histogram'