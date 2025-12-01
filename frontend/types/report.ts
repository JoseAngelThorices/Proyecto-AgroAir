// TypeScript types for report entities
export interface Report {
  id: string
  title: string
  type: ReportType
  farmlandId: string
  dateRange: {
    start: Date
    end: Date
  }
  data: any
  createdAt: Date
  createdBy: string
}

export type ReportType = 'irrigation' | 'nutrients' | 'yield' | 'climate' | 'comprehensive'