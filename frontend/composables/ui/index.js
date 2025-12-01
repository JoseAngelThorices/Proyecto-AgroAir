// Barrel export for UI composables
export { default as useChartConfig } from './useChartConfig.js'
export { default as useDatePicker } from './useDatePicker.js'
export { default as useDialog } from './useDialog.js'
export { default as useFilters } from './useFilters.js'
export { default as useModal } from './useModal.js'
export { default as useNotifications } from './useNotifications.js'
export { default as usePagination } from './usePagination.js'
export { default as useResponsive } from './useResponsive.js'
export { default as useSearch } from './useSearch.js'
export { default as useSensorChart } from './useSensorChart.js'
export { default as useSensorFilter } from './useSensorFilter.js'
// NOTE: The legacy `useSensorsView.js` file was removed to avoid duplication with the
// orchestrator. Re-export the orchestrator as `useSensorsView` for backward
// compatibility so old imports won't break. Prefer `useSensorsViewOrchestrator`
// in new code.
export { useSensorsViewOrchestrator as useSensorsView, useSensorsViewOrchestrator } from './useSensorsViewOrchestrator.js'
export { default as useSorting } from './useSorting.js'
export { default as useToast } from './useToast.js'

