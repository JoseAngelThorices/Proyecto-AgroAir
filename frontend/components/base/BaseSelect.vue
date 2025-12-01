<template>
  <div class="base-select-wrapper">
    <label v-if="label" :for="selectId" class="base-select-label">
      {{ label }}
      <span v-if="required" class="required-indicator">*</span>
    </label>

    <div class="base-select-container" :class="{ 'has-error': hasError, 'has-success': hasSuccess }">
      <div class="select-input" @click="toggleDropdown">
        <span v-if="selectedOption" class="selected-text">
          {{ selectedOption.label }}
        </span>
        <span v-else class="placeholder-text">
          {{ placeholder }}
        </span>

        <div class="select-arrow">
          <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            :class="{ 'rotated': isOpen }"
          >
            <polyline points="6,9 12,15 18,9"></polyline>
          </svg>
        </div>
      </div>

      <Transition name="dropdown">
        <div v-if="isOpen" class="select-dropdown" ref="dropdownRef">
          <div v-if="searchable" class="search-input-container">
            <BaseInput
              v-model="searchQuery"
              placeholder="Buscar..."
              size="small"
              @keydown.stop
            />
          </div>

          <div class="options-list" :style="{ maxHeight: dropdownMaxHeight }">
            <div
              v-for="option in filteredOptions"
              :key="option.value"
              :class="optionClasses(option)"
              @click="selectOption(option)"
            >
              <slot name="option" :option="option">
                {{ option.label }}
              </slot>
            </div>

            <div v-if="filteredOptions.length === 0" class="no-options">
              {{ noOptionsText }}
            </div>
          </div>
        </div>
      </Transition>
    </div>

    <div v-if="helpText && !hasError" class="base-select-help">
      {{ helpText }}
    </div>

    <div v-if="hasError" class="base-select-error">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="error-icon">
        <circle cx="12" cy="12" r="10"></circle>
        <line x1="15" y1="9" x2="9" y2="15"></line>
        <line x1="9" y1="9" x2="15" y2="15"></line>
      </svg>
      {{ errorMessage }}
    </div>

    <div v-if="hasSuccess && successMessage" class="base-select-success">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="success-icon">
        <polyline points="20,6 9,17 4,12"></polyline>
      </svg>
      {{ successMessage }}
    </div>
  </div>
</template>

<script setup>
import { v4 as uuidv4 } from 'uuid'
import { computed, nextTick, onUnmounted, ref, watch } from 'vue'
import BaseInput from './BaseInput.vue'

// Props
const props = defineProps({
  modelValue: {
    type: [String, Number, Object],
    default: null
  },
  options: {
    type: Array,
    default: () => [],
    validator: (value) => {
      return value.every(option =>
        typeof option === 'object' &&
        option.hasOwnProperty('value') &&
        option.hasOwnProperty('label')
      )
    }
  },
  label: {
    type: String,
    default: ''
  },
  placeholder: {
    type: String,
    default: 'Selecciona una opción'
  },
  helpText: {
    type: String,
    default: ''
  },
  errorMessage: {
    type: String,
    default: ''
  },
  successMessage: {
    type: String,
    default: ''
  },
  disabled: {
    type: Boolean,
    default: false
  },
  required: {
    type: Boolean,
    default: false
  },
  searchable: {
    type: Boolean,
    default: false
  },
  clearable: {
    type: Boolean,
    default: false
  },
  multiple: {
    type: Boolean,
    default: false
  },
  size: {
    type: String,
    default: 'medium',
    validator: (value) => ['small', 'medium', 'large'].includes(value)
  },
  maxHeight: {
    type: [String, Number],
    default: '200px'
  },
  noOptionsText: {
    type: String,
    default: 'No hay opciones disponibles'
  }
})

// Emits
const emit = defineEmits(['update:modelValue', 'change', 'open', 'close', 'search'])

// Reactive state
const isOpen = ref(false)
const searchQuery = ref('')
const dropdownRef = ref(null)

// Computed
const selectId = computed(() => `select-${uuidv4()}`)

const selectedOption = computed(() => {
  if (props.multiple) {
    return null // Multiple selection handled differently
  }

  return props.options.find(option => option.value === props.modelValue)
})

const filteredOptions = computed(() => {
  if (!props.searchable || !searchQuery.value) {
    return props.options
  }

  const query = searchQuery.value.toLowerCase()
  return props.options.filter(option =>
    option.label.toLowerCase().includes(query)
  )
})

const dropdownMaxHeight = computed(() => {
  return typeof props.maxHeight === 'number' ? `${props.maxHeight}px` : props.maxHeight
})

const hasError = computed(() => {
  return Boolean(props.errorMessage)
})

const hasSuccess = computed(() => {
  return Boolean(props.successMessage)
})

// Methods
const toggleDropdown = () => {
  if (props.disabled) return

  if (isOpen.value) {
    closeDropdown()
  } else {
    openDropdown()
  }
}

const openDropdown = () => {
  isOpen.value = true
  emit('open')
  nextTick(() => {
    addClickOutsideListener()
  })
}

const closeDropdown = () => {
  isOpen.value = false
  searchQuery.value = ''
  emit('close')
  removeClickOutsideListener()
}

const selectOption = (option) => {
  if (props.multiple) {
    // Handle multiple selection
    const currentValue = Array.isArray(props.modelValue) ? props.modelValue : []
    const isSelected = currentValue.includes(option.value)

    let newValue
    if (isSelected) {
      newValue = currentValue.filter(val => val !== option.value)
    } else {
      newValue = [...currentValue, option.value]
    }

    emit('update:modelValue', newValue)
    emit('change', newValue)
  } else {
    emit('update:modelValue', option.value)
    emit('change', option.value)
    closeDropdown()
  }
}

const optionClasses = (option) => {
  const classes = ['select-option']

  if (props.multiple) {
    const isSelected = Array.isArray(props.modelValue) && props.modelValue.includes(option.value)
    if (isSelected) classes.push('selected')
  } else {
    if (option.value === props.modelValue) classes.push('selected')
  }

  return classes
}

const addClickOutsideListener = () => {
  document.addEventListener('click', handleClickOutside)
}

const removeClickOutsideListener = () => {
  document.removeEventListener('click', handleClickOutside)
}

const handleClickOutside = (event) => {
  if (dropdownRef.value && !dropdownRef.value.contains(event.target)) {
    closeDropdown()
  }
}

const clearSelection = () => {
  emit('update:modelValue', props.multiple ? [] : null)
  emit('change', props.multiple ? [] : null)
}

// Watchers
watch(searchQuery, (newQuery) => {
  emit('search', newQuery)
})

// Lifecycle
onUnmounted(() => {
  removeClickOutsideListener()
})
</script>

<style lang="scss" scoped>
.base-select-wrapper {
  position: relative;
  margin-bottom: 1rem;
}

.base-select-label {
  display: block;
  margin-bottom: 0.5rem;
  font-size: 0.875rem;
  font-weight: 500;
  color: #495057;

  .required-indicator {
    color: #dc3545;
    margin-left: 0.25rem;
  }
}

.base-select-container {
  position: relative;

  &.has-error {
    .select-input {
      border-color: #dc3545;
      box-shadow: 0 0 0 0.2rem rgba(220, 53, 69, 0.25);
    }
  }

  &.has-success {
    .select-input {
      border-color: #28a745;
      box-shadow: 0 0 0 0.2rem rgba(40, 167, 69, 0.25);
    }
  }
}

.select-input {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.5rem 0.75rem;
  border: 1px solid #ced4da;
  border-radius: 0.375rem;
  background-color: #fff;
  cursor: pointer;
  transition: border-color 0.15s ease-in-out, box-shadow 0.15s ease-in-out;
  min-height: 2.5rem;

  &:hover:not(.disabled) {
    border-color: #adb5bd;
  }

  &:focus {
    outline: none;
    border-color: #80bdff;
    box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25);
  }

  &.disabled {
    background-color: #e9ecef;
    cursor: not-allowed;
    opacity: 1;
  }
}

.selected-text {
  flex: 1;
  color: #495057;
  font-size: 0.875rem;
}

.placeholder-text {
  flex: 1;
  color: #6c757d;
  font-size: 0.875rem;
}

.select-arrow {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-left: 0.5rem;
  transition: transform 0.2s ease-in-out;

  svg {
    &.rotated {
      transform: rotate(180deg);
    }
  }
}

.select-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  z-index: 1000;
  background-color: #fff;
  border: 1px solid #ced4da;
  border-radius: 0.375rem;
  box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
  margin-top: 0.25rem;
}

.search-input-container {
  padding: 0.5rem;
  border-bottom: 1px solid #dee2e6;
}

.options-list {
  max-height: 200px;
  overflow-y: auto;
}

.select-option {
  padding: 0.5rem 0.75rem;
  cursor: pointer;
  transition: background-color 0.15s ease-in-out;

  &:hover {
    background-color: #f8f9fa;
  }

  &.selected {
    background-color: #007bff;
    color: #fff;

    &:hover {
      background-color: #0056b3;
    }
  }
}

.no-options {
  padding: 0.75rem;
  color: #6c757d;
  text-align: center;
  font-style: italic;
}

.base-select-help {
  margin-top: 0.25rem;
  font-size: 0.75rem;
  color: #6c757d;
}

.base-select-error {
  display: flex;
  align-items: center;
  margin-top: 0.25rem;
  font-size: 0.75rem;
  color: #dc3545;

  .error-icon {
    margin-right: 0.25rem;
    flex-shrink: 0;
  }
}

.base-select-success {
  display: flex;
  align-items: center;
  margin-top: 0.25rem;
  font-size: 0.75rem;
  color: #28a745;

  .success-icon {
    margin-right: 0.25rem;
    flex-shrink: 0;
  }
}

// Dropdown transitions
.dropdown-enter-active,
.dropdown-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

// Dark theme support
@media (prefers-color-scheme: dark) {
  .base-select-label {
    color: #e9ecef;
  }

  .select-input {
    background-color: #343a40;
    border-color: #495057;
    color: #e9ecef;

    &:hover:not(.disabled) {
      border-color: #6c757d;
    }

    &:focus {
      border-color: #80bdff;
      box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25);
    }

    &.disabled {
      background-color: #495057;
    }
  }

  .selected-text {
    color: #e9ecef;
  }

  .placeholder-text {
    color: #adb5bd;
  }

  .select-dropdown {
    background-color: #343a40;
    border-color: #495057;
  }

  .select-option {
    color: #e9ecef;

    &:hover {
      background-color: #495057;
    }

    &.selected {
      background-color: #007bff;

      &:hover {
        background-color: #0056b3;
      }
    }
  }

  .no-options {
    color: #adb5bd;
  }

  .base-select-help {
    color: #adb5bd;
  }
}
</style>