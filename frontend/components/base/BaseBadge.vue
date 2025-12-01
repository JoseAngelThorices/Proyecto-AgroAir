<template>
  <span :class="badgeClasses">
    <slot>{{ text }}</slot>
  </span>
</template>

<script setup>
import { computed } from 'vue'

// Props
const props = defineProps({
  text: {
    type: String,
    default: ''
  },
  variant: {
    type: String,
    default: 'secondary',
    validator: (value) => ['primary', 'secondary', 'success', 'danger', 'warning', 'info', 'light', 'dark'].includes(value)
  },
  size: {
    type: String,
    default: 'medium',
    validator: (value) => ['small', 'medium', 'large'].includes(value)
  },
  pill: {
    type: Boolean,
    default: false
  },
  outlined: {
    type: Boolean,
    default: false
  }
})

// Computed
const badgeClasses = computed(() => {
  return [
    'base-badge',
    `base-badge--${props.variant}`,
    `base-badge--${props.size}`,
    {
      'base-badge--pill': props.pill,
      'base-badge--outlined': props.outlined
    }
  ]
})
</script>

<style lang="scss" scoped>
.base-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0.25rem 0.5rem;
  font-size: 0.75rem;
  font-weight: 600;
  line-height: 1;
  text-align: center;
  white-space: nowrap;
  vertical-align: baseline;
  border-radius: 0.25rem;
  border: 1px solid transparent;
  transition: color 0.15s ease-in-out, background-color 0.15s ease-in-out, border-color 0.15s ease-in-out;

  // Variants
  &--primary {
    color: #fff;
    background-color: #007bff;
    border-color: #007bff;
  }

  &--secondary {
    color: #fff;
    background-color: #6c757d;
    border-color: #6c757d;
  }

  &--success {
    color: #fff;
    background-color: #28a745;
    border-color: #28a745;
  }

  &--danger {
    color: #fff;
    background-color: #dc3545;
    border-color: #dc3545;
  }

  &--warning {
    color: #212529;
    background-color: #ffc107;
    border-color: #ffc107;
  }

  &--info {
    color: #fff;
    background-color: #17a2b8;
    border-color: #17a2b8;
  }

  &--light {
    color: #212529;
    background-color: #f8f9fa;
    border-color: #f8f9fa;
  }

  &--dark {
    color: #fff;
    background-color: #343a40;
    border-color: #343a40;
  }

  // Sizes
  &--small {
    padding: 0.125rem 0.25rem;
    font-size: 0.625rem;
  }

  &--large {
    padding: 0.5rem 0.75rem;
    font-size: 0.875rem;
  }

  // States
  &--pill {
    border-radius: 10rem;
  }

  &--outlined {
    &--primary {
      color: #007bff;
      background-color: transparent;
      border-color: #007bff;
    }

    &--secondary {
      color: #6c757d;
      background-color: transparent;
      border-color: #6c757d;
    }

    &--success {
      color: #28a745;
      background-color: transparent;
      border-color: #28a745;
    }

    &--danger {
      color: #dc3545;
      background-color: transparent;
      border-color: #dc3545;
    }

    &--warning {
      color: #856404;
      background-color: transparent;
      border-color: #ffc107;
    }

    &--info {
      color: #0c5460;
      background-color: transparent;
      border-color: #17a2b8;
    }

    &--light {
      color: #818182;
      background-color: transparent;
      border-color: #f8f9fa;
    }

    &--dark {
      color: #343a40;
      background-color: transparent;
      border-color: #343a40;
    }
  }
}

// Dark theme support
@media (prefers-color-scheme: dark) {
  .base-badge {
    &--light {
      color: #212529;
      background-color: #f8f9fa;
      border-color: #f8f9fa;
    }

    &--outlined {
      &--light {
        color: #f8f9fa;
        background-color: transparent;
        border-color: #f8f9fa;
      }
    }
  }
}
</style>