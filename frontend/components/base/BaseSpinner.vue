<template>
  <div :class="spinnerClasses" role="status">
    <span class="sr-only">{{ loadingText }}</span>
  </div>
</template>

<script setup>
import { computed } from 'vue'

// Props
const props = defineProps({
  size: {
    type: String,
    default: 'medium',
    validator: (value) => ['small', 'medium', 'large'].includes(value)
  },
  variant: {
    type: String,
    default: 'primary',
    validator: (value) => ['primary', 'secondary', 'success', 'danger', 'warning', 'info', 'light', 'dark'].includes(value)
  },
  type: {
    type: String,
    default: 'border',
    validator: (value) => ['border', 'grow'].includes(value)
  },
  loadingText: {
    type: String,
    default: 'Loading...'
  }
})

// Computed
const spinnerClasses = computed(() => {
  return [
    'base-spinner',
    `base-spinner--${props.type}`,
    `base-spinner--${props.size}`,
    `base-spinner--${props.variant}`
  ]
})
</script>

<style lang="scss" scoped>
.base-spinner {
  display: inline-block;
  border-radius: 50%;
  animation: spinner-border 0.75s linear infinite;

  // Types
  &--border {
    border: 0.25em solid currentColor;
    border-right-color: transparent;
  }

  &--grow {
    background-color: currentColor;
    animation-name: spinner-grow;
  }

  // Sizes
  &--small {
    width: 1rem;
    height: 1rem;
  }

  &--medium {
    width: 2rem;
    height: 2rem;
  }

  &--large {
    width: 3rem;
    height: 3rem;
  }

  // Variants
  &--primary {
    color: #007bff;
  }

  &--secondary {
    color: #6c757d;
  }

  &--success {
    color: #28a745;
  }

  &--danger {
    color: #dc3545;
  }

  &--warning {
    color: #ffc107;
  }

  &--info {
    color: #17a2b8;
  }

  &--light {
    color: #f8f9fa;
  }

  &--dark {
    color: #343a40;
  }
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

@keyframes spinner-border {
  to {
    transform: rotate(360deg);
  }
}

@keyframes spinner-grow {
  0% {
    transform: scale(0);
  }
  50% {
    opacity: 1;
    transform: scale(0.5);
  }
}
</style>