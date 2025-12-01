// TypeScript types for indicator entities
export interface Indicator {
  id: string
  name: string
  type: IndicatorType
  farmlandId: string
  value: number
  unit: string
  timestamp: Date
  status: IndicatorStatus
}

export type IndicatorType = 'irrigation' | 'nutrients' | 'soil' | 'crop' | 'climate'
export type IndicatorStatus = 'normal' | 'warning' | 'critical'