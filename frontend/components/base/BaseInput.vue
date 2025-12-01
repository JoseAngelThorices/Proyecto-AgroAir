<template>
  <div class="base-input-wrapper">
    <label v-if="label" :for="inputId" class="base-input-label">
      {{ label }}
      <span v-if="required" class="required-indicator">*</span>
    </label>

    <div class="base-input-container" :class="{ 'has-error': hasError, 'has-success': hasSuccess }">
      <div v-if="prepend" class="input-group-prepend">
        <slot name="prepend" />
      </div>

      <input
        :id="inputId"
        ref="inputRef"
        :type="inputType"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :readonly="readonly"
        :maxlength="maxlength"
        :minlength="minlength"
        :max="max"
        :min="min"
        :step="step"
        :pattern="pattern"
        :autocomplete="autocomplete"
        :class="inputClasses"
        @input="handleInput"
        @blur="handleBlur"
        @focus="handleFocus"
        @change="handleChange"
        @keydown="handleKeydown"
      />

      <div v-if="append" class="input-group-append">
        <slot name="append" />
      </div>

      <BaseButton
        v-if="clearable && modelValue && !disabled && !readonly"
        variant="text"
        size="small"
        class="clear-button"
        @click="clearInput"
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="18" y1="6" x2="6" y2="18"></line>
          <line x1="6" y1="6" x2="18" y2="18"></line>
        </svg>
      </BaseButton>
    </div>

    <div v-if="helpText && !hasError" class="base-input-help">
      {{ helpText }}
    </div>

    <div v-if="hasError" class="base-input-error">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="error-icon">
        <circle cx="12" cy="12" r="10"></circle>
        <line x1="15" y1="9" x2="9" y2="15"></line>
        <line x1="9" y1="9" x2="15" y2="15"></line>
      </svg>
      {{ errorMessage }}
    </div>

    <div v-if="hasSuccess && successMessage" class="base-input-success">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="success-icon">
        <polyline points="20,6 9,17 4,12"></polyline>
      </svg>
      {{ successMessage }}
    </div>
  </div>
</template>

<script setup>
import { v4 as uuidv4 } from 'uuid'
import { computed, nextTick, ref } from 'vue'
import BaseButton from './BaseButton.vue'

// Props
const props = defineProps({
  modelValue: {
    type: [String, Number],
    default: ''
  },
  type: {
    type: String,
    default: 'text',
    validator: (value) => ['text', 'password', 'email', 'number', 'tel', 'url', 'search', 'date', 'datetime-local', 'month', 'week', 'time'].includes(value)
  },
  label: {
    type: String,
    default: ''
  },
  placeholder: {
    type: String,
    default: ''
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
  readonly: {
    type: Boolean,
    default: false
  },
  required: {
    type: Boolean,
    default: false
  },
  clearable: {
    type: Boolean,
    default: false
  },
  size: {
    type: String,
    default: 'medium',
    validator: (value) => ['small', 'medium', 'large'].includes(value)
  },
  maxlength: {
    type: [String, Number],
    default: null
  },
  minlength: {
    type: [String, Number],
    default: null
  },
  max: {
    type: [String, Number],
    default: null
  },
  min: {
    type: [String, Number],
    default: null
  },
  step: {
    type: [String, Number],
    default: null
  },
  pattern: {
    type: String,
    default: ''
  },
  autocomplete: {
    type: String,
    default: 'off'
  },
  prepend: {
    type: Boolean,
    default: false
  },
  append: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['update:modelValue', 'input', 'blur', 'focus', 'change', 'clear', 'keydown'])

// Refs
const inputRef = ref(null)

// Computed
const inputId = computed(() => `input-${uuidv4()}`)

const inputType = computed(() => {
  if (props.type === 'password' && showPassword.value) {
    return 'text'
  }
  return props.type
})

const inputClasses = computed(() => {
  return [
    'base-input',
    `base-input--${props.size}`,
    {
      'base-input--disabled': props.disabled,
      'base-input--readonly': props.readonly,
      'base-input--error': hasError.value,
      'base-input--success': hasSuccess.value
    }
  ]
})

const hasError = computed(() => {
  return Boolean(props.errorMessage)
})

const hasSuccess = computed(() => {
  return Boolean(props.successMessage)
})

const showPassword = ref(false)

// Methods
const handleInput = (event) => {
  const value = event.target.value
  emit('update:modelValue', value)
  emit('input', event)
}

const handleBlur = (event) => {
  emit('blur', event)
}

const handleFocus = (event) => {
  emit('focus', event)
}

const handleChange = (event) => {
  emit('change', event)
}

const handleKeydown = (event) => {
  emit('keydown', event)
}

const clearInput = () => {
  emit('update:modelValue', '')
  emit('clear')
  nextTick(() => {
    inputRef.value?.focus()
  })
}

const focus = () => {
  inputRef.value?.focus()
}

const blur = () => {
  inputRef.value?.blur()
}

const select = () => {
  inputRef.value?.select()
}

// Expose methods
defineExpose({
  focus,
  blur,
  select
})
</script>

<style lang="scss" scoped>
.base-input-wrapper {
  margin-bottom: 1rem;
}

.base-input-label {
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

.base-input-container {
  position: relative;
  display: flex;
  align-items: center;

  &.has-error {
    .base-input {
      border-color: #dc3545;
      box-shadow: 0 0 0 0.2rem rgba(220, 53, 69, 0.25);
    }
  }

  &.has-success {
    .base-input {
      border-color: #28a745;
      box-shadow: 0 0 0 0.2rem rgba(40, 167, 69, 0.25);
    }
  }
}

.base-input {
  flex: 1;
  padding: 0.5rem 0.75rem;
  border: 1px solid #ced4da;
  border-radius: 0.375rem;
  font-size: 0.875rem;
  line-height: 1.5;
  color: #495057;
  background-color: #fff;
  transition: border-color 0.15s ease-in-out, box-shadow 0.15s ease-in-out;

  &:focus {
    outline: none;
    border-color: #80bdff;
    box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25);
  }

  &::placeholder {
    color: #6c757d;
    opacity: 1;
  }

  &:disabled,
  &--disabled {
    background-color: #e9ecef;
    opacity: 1;
    cursor: not-allowed;
  }

  &--readonly {
    background-color: #e9ecef;
    cursor: default;
  }

  // Sizes
  &--small {
    padding: 0.25rem 0.5rem;
    font-size: 0.75rem;
    border-radius: 0.25rem;
  }

  &--large {
    padding: 0.75rem 1rem;
    font-size: 1rem;
    border-radius: 0.5rem;
  }
}

.input-group-prepend,
.input-group-append {
  display: flex;
  align-items: center;
  padding: 0.5rem 0.75rem;
  background-color: #e9ecef;
  border: 1px solid #ced4da;
  color: #495057;

  &:first-child {
    border-right: 0;
    border-top-left-radius: 0.375rem;
    border-bottom-left-radius: 0.375rem;
  }

  &:last-child {
    border-left: 0;
    border-top-right-radius: 0.375rem;
    border-bottom-right-radius: 0.375rem;
  }
}

.clear-button {
  position: absolute;
  right: 0.5rem;
  top: 50%;
  transform: translateY(-50%);
  padding: 0.25rem;
  border: none;
  background: transparent;
  color: #6c757d;
  cursor: pointer;
  border-radius: 0.25rem;
  transition: color 0.15s ease-in-out;

  &:hover {
    color: #495057;
    background-color: rgba(108, 117, 125, 0.1);
  }
}

.base-input-help {
  margin-top: 0.25rem;
  font-size: 0.75rem;
  color: #6c757d;
}

.base-input-error {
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

.base-input-success {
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

// Dark theme support
@media (prefers-color-scheme: dark) {
  .base-input-label {
    color: #e9ecef;
  }

  .base-input {
    color: #e9ecef;
    background-color: #343a40;
    border-color: #495057;

    &:focus {
      border-color: #80bdff;
      box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25);
    }

    &::placeholder {
      color: #adb5bd;
    }

    &:disabled,
    &--disabled {
      background-color: #495057;
      border-color: #6c757d;
    }

    &--readonly {
      background-color: #495057;
    }
  }

  .input-group-prepend,
  .input-group-append {
    background-color: #495057;
    border-color: #6c757d;
    color: #e9ecef;
  }

  .clear-button {
    color: #adb5bd;

    &:hover {
      color: #e9ecef;
      background-color: rgba(173, 181, 189, 0.1);
    }
  }

  .base-input-help {
    color: #adb5bd;
  }
}
</style>