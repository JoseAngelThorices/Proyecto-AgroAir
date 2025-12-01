<template>
  <button
    :class="buttonClasses"
    :disabled="disabled || loading"
    :type="type"
    @click="handleClick"
  >
    <BaseSpinner
      v-if="loading"
      size="small"
      class="button-spinner"
    />
    <slot v-if="!loading" />
    <span v-if="loading && loadingText" class="loading-text">
      {{ loadingText }}
    </span>
  </button>
</template>

<script setup>
import { computed } from 'vue'
import BaseSpinner from './BaseSpinner.vue'

// Props
const props = defineProps({
  variant: {
    type: String,
    default: 'primary',
    validator: (value) => ['primary', 'secondary', 'success', 'danger', 'warning', 'info', 'light', 'dark', 'outline-primary', 'outline-secondary', 'outline-success', 'outline-danger', 'outline-warning', 'outline-info', 'outline-light', 'outline-dark', 'link', 'text'].includes(value)
  },
  size: {
    type: String,
    default: 'medium',
    validator: (value) => ['small', 'medium', 'large'].includes(value)
  },
  disabled: {
    type: Boolean,
    default: false
  },
  loading: {
    type: Boolean,
    default: false
  },
  loadingText: {
    type: String,
    default: ''
  },
  block: {
    type: Boolean,
    default: false
  },
  rounded: {
    type: Boolean,
    default: false
  },
  type: {
    type: String,
    default: 'button',
    validator: (value) => ['button', 'submit', 'reset'].includes(value)
  }
})

// Emits
const emit = defineEmits(['click'])

// Computed
const buttonClasses = computed(() => {
  return [
    'base-button',
    `base-button--${props.variant}`,
    `base-button--${props.size}`,
    {
      'base-button--block': props.block,
      'base-button--rounded': props.rounded,
      'base-button--disabled': props.disabled,
      'base-button--loading': props.loading
    }
  ]
})

// Methods
const handleClick = (event) => {
  if (props.disabled || props.loading) {
    event.preventDefault()
    return
  }

  emit('click', event)
}
</script>

<style lang="scss" scoped>
.base-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  border: 1px solid transparent;
  border-radius: 0.375rem;
  font-size: 0.875rem;
  font-weight: 500;
  line-height: 1.25;
  text-decoration: none;
  cursor: pointer;
  transition: all 0.15s ease-in-out;
  user-select: none;
  position: relative;

  &:focus {
    outline: none;
    box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25);
  }

  &:hover:not(.base-button--disabled):not(.base-button--loading) {
    text-decoration: none;
  }

  &:active:not(.base-button--disabled):not(.base-button--loading) {
    transform: translateY(1px);
  }

  // Variants
  &--primary {
    color: #fff;
    background-color: #007bff;
    border-color: #007bff;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      background-color: #0056b3;
      border-color: #004085;
    }
  }

  &--secondary {
    color: #fff;
    background-color: #6c757d;
    border-color: #6c757d;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      background-color: #545b62;
      border-color: #4e555b;
    }
  }

  &--success {
    color: #fff;
    background-color: #28a745;
    border-color: #28a745;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      background-color: #1e7e34;
      border-color: #1c7430;
    }
  }

  &--danger {
    color: #fff;
    background-color: #dc3545;
    border-color: #dc3545;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      background-color: #bd2130;
      border-color: #b21f2d;
    }
  }

  &--warning {
    color: #212529;
    background-color: #ffc107;
    border-color: #ffc107;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      background-color: #e0a800;
      border-color: #d39e00;
    }
  }

  &--info {
    color: #fff;
    background-color: #17a2b8;
    border-color: #17a2b8;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      background-color: #117a8b;
      border-color: #10707f;
    }
  }

  &--light {
    color: #212529;
    background-color: #f8f9fa;
    border-color: #f8f9fa;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      background-color: #e2e6ea;
      border-color: #dae0e5;
    }
  }

  &--dark {
    color: #fff;
    background-color: #343a40;
    border-color: #343a40;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      background-color: #23272b;
      border-color: #1d2124;
    }
  }

  // Outline variants
  &--outline-primary {
    color: #007bff;
    background-color: transparent;
    border-color: #007bff;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      color: #fff;
      background-color: #007bff;
      border-color: #007bff;
    }
  }

  &--outline-secondary {
    color: #6c757d;
    background-color: transparent;
    border-color: #6c757d;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      color: #fff;
      background-color: #6c757d;
      border-color: #6c757d;
    }
  }

  &--outline-success {
    color: #28a745;
    background-color: transparent;
    border-color: #28a745;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      color: #fff;
      background-color: #28a745;
      border-color: #28a745;
    }
  }

  &--outline-danger {
    color: #dc3545;
    background-color: transparent;
    border-color: #dc3545;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      color: #fff;
      background-color: #dc3545;
      border-color: #dc3545;
    }
  }

  &--outline-warning {
    color: #ffc107;
    background-color: transparent;
    border-color: #ffc107;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      color: #212529;
      background-color: #ffc107;
      border-color: #ffc107;
    }
  }

  &--outline-info {
    color: #17a2b8;
    background-color: transparent;
    border-color: #17a2b8;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      color: #fff;
      background-color: #17a2b8;
      border-color: #17a2b8;
    }
  }

  &--outline-light {
    color: #f8f9fa;
    background-color: transparent;
    border-color: #f8f9fa;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      color: #212529;
      background-color: #f8f9fa;
      border-color: #f8f9fa;
    }
  }

  &--outline-dark {
    color: #343a40;
    background-color: transparent;
    border-color: #343a40;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      color: #fff;
      background-color: #343a40;
      border-color: #343a40;
    }
  }

  // Link and text variants
  &--link {
    color: #007bff;
    background-color: transparent;
    border-color: transparent;
    text-decoration: none;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      color: #0056b3;
      text-decoration: underline;
    }
  }

  &--text {
    color: #6c757d;
    background-color: transparent;
    border-color: transparent;

    &:hover:not(.base-button--disabled):not(.base-button--loading) {
      color: #545b62;
      background-color: rgba(108, 117, 125, 0.1);
    }
  }

  // Sizes
  &--small {
    padding: 0.25rem 0.5rem;
    font-size: 0.75rem;
    border-radius: 0.25rem;
  }

  &--large {
    padding: 0.75rem 1.5rem;
    font-size: 1rem;
    border-radius: 0.5rem;
  }

  // States
  &--block {
    display: block;
    width: 100%;
  }

  &--rounded {
    border-radius: 50rem;
  }

  &--disabled,
  &--loading {
    opacity: 0.65;
    cursor: not-allowed;
    pointer-events: none;
  }

  // Spinner
  .button-spinner {
    margin-right: 0.25rem;
  }

  .loading-text {
    margin-left: 0.25rem;
  }
}

// Dark theme support
@media (prefers-color-scheme: dark) {
  .base-button {
    &--light {
      color: #212529;
      background-color: #f8f9fa;
      border-color: #f8f9fa;

      &:hover:not(.base-button--disabled):not(.base-button--loading) {
        background-color: #e2e6ea;
        border-color: #dae0e5;
      }
    }

    &--outline-light {
      color: #f8f9fa;
      background-color: transparent;
      border-color: #f8f9fa;

      &:hover:not(.base-button--disabled):not(.base-button--loading) {
        color: #212529;
        background-color: #f8f9fa;
        border-color: #f8f9fa;
      }
    }
  }
}
</style>