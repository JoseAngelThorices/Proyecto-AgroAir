<template>
  <div class="base-table-wrapper">
    <div v-if="hasHeader" class="table-header">
      <div class="table-title-section">
        <h3 v-if="title" class="table-title">{{ title }}</h3>
        <p v-if="subtitle" class="table-subtitle">{{ subtitle }}</p>
      </div>

      <div class="table-actions">
        <slot name="actions" />
      </div>
    </div>

    <div class="table-container" :class="{ 'table-responsive': responsive }">
      <table :class="tableClasses">
        <thead v-if="showHeader">
          <tr>
            <th
              v-for="column in columns"
              :key="column.key"
              :class="columnClasses(column)"
              :style="columnStyles(column)"
              @click="handleSort(column)"
            >
              <div class="header-content">
                <slot :name="`header-${column.key}`" :column="column">
                  {{ column.label }}
                </slot>

                <div v-if="column.sortable" class="sort-indicator">
                  <svg
                    v-if="sortKey === column.key && sortOrder === 'asc'"
                    width="12"
                    height="12"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <polyline points="18,15 12,9 6,15"></polyline>
                  </svg>
                  <svg
                    v-else-if="sortKey === column.key && sortOrder === 'desc'"
                    width="12"
                    height="12"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <polyline points="6,9 12,15 18,9"></polyline>
                  </svg>
                  <svg
                    v-else
                    width="12"
                    height="12"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    class="sort-icon"
                  >
                    <path d="M7 16V4m0 0L3 8m4-4 4 4m6 0v12m0 0 4-4m-4 4-4-4"></path>
                  </svg>
                </div>
              </div>
            </th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="(row, rowIndex) in paginatedData"
            :key="getRowKey(row, rowIndex)"
            :class="rowClasses(row, rowIndex)"
            @click="handleRowClick(row, rowIndex)"
          >
            <td
              v-for="column in columns"
              :key="column.key"
              :class="cellClasses(column)"
              :style="columnStyles(column)"
            >
              <slot
                :name="`cell-${column.key}`"
                :row="row"
                :column="column"
                :value="getCellValue(row, column)"
                :index="rowIndex"
              >
                {{ formatCellValue(getCellValue(row, column), column) }}
              </slot>
            </td>
          </tr>

          <tr v-if="paginatedData.length === 0" class="empty-row">
            <td :colspan="columns.length" class="empty-cell">
              <slot name="empty">
                <div class="empty-state">
                  <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1">
                    <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
                    <line x1="9" y1="9" x2="15" y2="15"></line>
                    <line x1="15" y1="9" x2="9" y2="15"></line>
                  </svg>
                  <p>{{ emptyText }}</p>
                </div>
              </slot>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="showPagination && totalPages > 1" class="table-footer">
      <div class="pagination-info">
        <span class="pagination-text">
          Mostrando {{ startItem }} a {{ endItem }} de {{ totalItems }} entradas
        </span>
      </div>

      <div class="pagination-controls">
        <BaseButton
          variant="outline-secondary"
          size="small"
          :disabled="currentPage === 1"
          @click="goToPage(1)"
        >
          Primera
        </BaseButton>

        <BaseButton
          variant="outline-secondary"
          size="small"
          :disabled="currentPage === 1"
          @click="goToPage(currentPage - 1)"
        >
          Anterior
        </BaseButton>

        <span class="page-info">
          Página {{ currentPage }} de {{ totalPages }}
        </span>

        <BaseButton
          variant="outline-secondary"
          size="small"
          :disabled="currentPage === totalPages"
          @click="goToPage(currentPage + 1)"
        >
          Siguiente
        </BaseButton>

        <BaseButton
          variant="outline-secondary"
          size="small"
          :disabled="currentPage === totalPages"
          @click="goToPage(totalPages)"
        >
          Última
        </BaseButton>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import BaseButton from './BaseButton.vue'

// Props
const props = defineProps({
  data: {
    type: Array,
    default: () => []
  },
  columns: {
    type: Array,
    default: () => [],
    validator: (value) => {
      return value.every(column =>
        typeof column === 'object' &&
        column.hasOwnProperty('key') &&
        column.hasOwnProperty('label')
      )
    }
  },
  title: {
    type: String,
    default: ''
  },
  subtitle: {
    type: String,
    default: ''
  },
  emptyText: {
    type: String,
    default: 'No hay datos disponibles'
  },
  responsive: {
    type: Boolean,
    default: true
  },
  striped: {
    type: Boolean,
    default: false
  },
  bordered: {
    type: Boolean,
    default: true
  },
  hover: {
    type: Boolean,
    default: false
  },
  small: {
    type: Boolean,
    default: false
  },
  showHeader: {
    type: Boolean,
    default: true
  },
  sortable: {
    type: Boolean,
    default: false
  },
  sortKey: {
    type: String,
    default: ''
  },
  sortOrder: {
    type: String,
    default: 'asc',
    validator: (value) => ['asc', 'desc'].includes(value)
  },
  paginated: {
    type: Boolean,
    default: false
  },
  pageSize: {
    type: Number,
    default: 10
  },
  currentPage: {
    type: Number,
    default: 1
  },
  showPagination: {
    type: Boolean,
    default: true
  }
})

// Emits
const emit = defineEmits(['sort', 'row-click', 'page-change'])

// Reactive state
const internalSortKey = ref(props.sortKey)
const internalSortOrder = ref(props.sortOrder)
const internalCurrentPage = ref(props.currentPage)

// Computed
const tableClasses = computed(() => {
  return [
    'base-table',
    {
      'table-striped': props.striped,
      'table-bordered': props.bordered,
      'table-hover': props.hover,
      'table-sm': props.small
    }
  ]
})

const sortedData = computed(() => {
  if (!internalSortKey.value || !props.sortable) {
    return props.data
  }

  return [...props.data].sort((a, b) => {
    const aValue = getCellValue(a, { key: internalSortKey.value })
    const bValue = getCellValue(b, { key: internalSortKey.value })

    let result = 0

    if (aValue < bValue) {
      result = -1
    } else if (aValue > bValue) {
      result = 1
    }

    return internalSortOrder.value === 'desc' ? -result : result
  })
})

const paginatedData = computed(() => {
  if (!props.paginated) {
    return sortedData.value
  }

  const start = (internalCurrentPage.value - 1) * props.pageSize
  const end = start + props.pageSize

  return sortedData.value.slice(start, end)
})

const totalItems = computed(() => {
  return props.data.length
})

const totalPages = computed(() => {
  if (!props.paginated) return 1
  return Math.ceil(totalItems.value / props.pageSize)
})

const startItem = computed(() => {
  if (!props.paginated) return 1
  return (internalCurrentPage.value - 1) * props.pageSize + 1
})

const endItem = computed(() => {
  if (!props.paginated) return totalItems.value
  const end = internalCurrentPage.value * props.pageSize
  return Math.min(end, totalItems.value)
})

const hasHeader = computed(() => {
  return Boolean(props.title || props.subtitle || $slots.actions)
})

// Methods
const getRowKey = (row, index) => {
  return row.id || row._id || index
}

const getCellValue = (row, column) => {
  if (typeof column.key === 'function') {
    return column.key(row)
  }

  return row[column.key]
}

const formatCellValue = (value, column) => {
  if (column.formatter && typeof column.formatter === 'function') {
    return column.formatter(value)
  }

  return value
}

const columnClasses = (column) => {
  return [
    'table-column',
    `column-${column.key}`,
    {
      'sortable': column.sortable,
      'sorted': internalSortKey.value === column.key
    }
  ]
}

const columnStyles = (column) => {
  const styles = {}

  if (column.width) {
    styles.width = typeof column.width === 'number' ? `${column.width}px` : column.width
  }

  if (column.minWidth) {
    styles.minWidth = typeof column.minWidth === 'number' ? `${column.minWidth}px` : column.minWidth
  }

  if (column.maxWidth) {
    styles.maxWidth = typeof column.maxWidth === 'number' ? `${column.maxWidth}px` : column.maxWidth
  }

  return styles
}

const cellClasses = (column) => {
  return [
    'table-cell',
    `cell-${column.key}`
  ]
}

const rowClasses = (row, index) => {
  return [
    'table-row',
    `row-${index}`,
    {
      'even': index % 2 === 0,
      'odd': index % 2 !== 0
    }
  ]
}

const handleSort = (column) => {
  if (!column.sortable) return

  if (internalSortKey.value === column.key) {
    internalSortOrder.value = internalSortOrder.value === 'asc' ? 'desc' : 'asc'
  } else {
    internalSortKey.value = column.key
    internalSortOrder.value = 'asc'
  }

  emit('sort', {
    key: internalSortKey.value,
    order: internalSortOrder.value
  })
}

const handleRowClick = (row, index) => {
  emit('row-click', { row, index })
}

const goToPage = (page) => {
  if (page < 1 || page > totalPages.value) return

  internalCurrentPage.value = page
  emit('page-change', page)
}

// Watchers
watch(() => props.sortKey, (newKey) => {
  internalSortKey.value = newKey
})

watch(() => props.sortOrder, (newOrder) => {
  internalSortOrder.value = newOrder
})

watch(() => props.currentPage, (newPage) => {
  internalCurrentPage.value = newPage
})
</script>

<style lang="scss" scoped>
.base-table-wrapper {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 0;
}

.table-title-section {
  flex: 1;
}

.table-title {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 500;
  color: #495057;
}

.table-subtitle {
  margin: 0.25rem 0 0 0;
  font-size: 0.875rem;
  color: #6c757d;
}

.table-actions {
  display: flex;
  gap: 0.5rem;
}

.table-container {
  overflow-x: auto;

  &.table-responsive {
    border: 1px solid #dee2e6;
    border-radius: 0.375rem;
  }
}

.base-table {
  width: 100%;
  margin-bottom: 0;
  color: #495057;
  background-color: #fff;

  th,
  td {
    padding: 0.75rem;
    vertical-align: top;
    border-top: 1px solid #dee2e6;
  }

  thead th {
    vertical-align: bottom;
    border-bottom: 2px solid #dee2e6;
    background-color: #f8f9fa;
    font-weight: 600;
    color: #495057;
  }

  tbody {
    tr {
      &:hover {
        background-color: #f8f9fa;
      }
    }
  }

  // Variants
  &.table-striped {
    tbody tr:nth-of-type(odd) {
      background-color: rgba(0, 0, 0, 0.05);
    }
  }

  &.table-bordered {
    border: 1px solid #dee2e6;

    th,
    td {
      border: 1px solid #dee2e6;
    }

    thead th {
      border-bottom-width: 2px;
    }
  }

  &.table-hover {
    tbody tr:hover {
      color: #495057;
      background-color: rgba(0, 0, 0, 0.075);
    }
  }

  &.table-sm {
    th,
    td {
      padding: 0.3rem;
    }
  }
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.sort-indicator {
  display: flex;
  align-items: center;
  color: #6c757d;
  transition: color 0.15s ease-in-out;

  .sort-icon {
    opacity: 0.5;
  }
}

.table-column.sortable {
  cursor: pointer;
  user-select: none;

  &:hover .sort-indicator {
    color: #495057;
  }

  &.sorted .sort-indicator {
    color: #007bff;
  }
}

.empty-row {
  .empty-cell {
    text-align: center;
    padding: 3rem 1rem;
    border: none;
  }
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
  color: #6c757d;

  svg {
    opacity: 0.5;
  }

  p {
    margin: 0;
    font-style: italic;
  }
}

.table-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 0;
  border-top: 1px solid #dee2e6;
}

.pagination-info {
  font-size: 0.875rem;
  color: #6c757d;
}

.pagination-controls {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.page-info {
  font-size: 0.875rem;
  color: #495057;
  margin: 0 0.5rem;
}

// Dark theme support
@media (prefers-color-scheme: dark) {
  .table-title {
    color: #e9ecef;
  }

  .table-subtitle {
    color: #adb5bd;
  }

  .base-table {
    color: #e9ecef;
    background-color: #343a40;

    th,
    td {
      border-top-color: #495057;
    }

    thead th {
      background-color: #495057;
      border-bottom-color: #6c757d;
      color: #e9ecef;
    }

    tbody tr:hover {
      background-color: #495057;
    }

    &.table-striped tbody tr:nth-of-type(odd) {
      background-color: rgba(255, 255, 255, 0.05);
    }

    &.table-bordered {
      border-color: #495057;

      th,
      td {
        border-color: #495057;
      }
    }

    &.table-hover tbody tr:hover {
      background-color: #495057;
    }
  }

  .sort-indicator {
    color: #adb5bd;

    &:hover {
      color: #e9ecef;
    }
  }

  .table-column.sorted .sort-indicator {
    color: #007bff;
  }

  .empty-state {
    color: #adb5bd;

    svg {
      opacity: 0.5;
    }
  }

  .table-footer {
    border-top-color: #495057;
  }

  .pagination-info {
    color: #adb5bd;
  }

  .page-info {
    color: #e9ecef;
  }
}
</style>