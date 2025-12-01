<template>
  <div :class="cardClasses">
    <div v-if="hasHeader" class="base-card-header">
      <slot name="header">
        <div class="card-header-content">
          <h5 v-if="title" class="card-title">{{ title }}</h5>
          <h6 v-if="subtitle" class="card-subtitle">{{ subtitle }}</h6>
        </div>
      </slot>

      <div v-if="closable" class="card-header-actions">
        <BaseButton
          v-if="collapsible"
          variant="text"
          size="small"
          @click="toggleCollapse"
          class="collapse-button"
        >
          <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            :style="{ transform: isCollapsed ? 'rotate(0deg)' : 'rotate(180deg)' }"
          >
            <polyline points="6,9 12,15 18,9"></polyline>
          </svg>
        </BaseButton>

        <BaseButton
          v-if="closable"
          variant="text"
          size="small"
          @click="handleClose"
          class="close-button"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </BaseButton>
      </div>
    </div>

    <div v-if="!isCollapsed" class="base-card-body">
      <slot />
    </div>

    <div v-if="hasFooter && !isCollapsed" class="base-card-footer">
      <slot name="footer" />
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import BaseButton from './BaseButton.vue'

// Props
const props = defineProps({
  title: {
    type: String,
    default: ''
  },
  subtitle: {
    type: String,
    default: ''
  },
  variant: {
    type: String,
    default: 'default',
    validator: (value) => ['default', 'primary', 'secondary', 'success', 'danger', 'warning', 'info', 'light', 'dark'].includes(value)
  },
  size: {
    type: String,
    default: 'medium',
    validator: (value) => ['small', 'medium', 'large'].includes(value)
  },
  shadow: {
    type: String,
    default: 'small',
    validator: (value) => ['none', 'small', 'medium', 'large'].includes(value)
  },
  border: {
    type: Boolean,
    default: true
  },
  rounded: {
    type: Boolean,
    default: true
  },
  closable: {
    type: Boolean,
    default: false
  },
  collapsible: {
    type: Boolean,
    default: false
  },
  collapsed: {
    type: Boolean,
    default: false
  },
  hover: {
    type: Boolean,
    default: false
  },
  clickable: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['close', 'collapse', 'click'])

// Reactive state
const isCollapsed = ref(props.collapsed)

// Computed
const cardClasses = computed(() => {
  return [
    'base-card',
    `base-card--${props.variant}`,
    `base-card--${props.size}`,
    `base-card--shadow-${props.shadow}`,
    {
      'base-card--no-border': !props.border,
      'base-card--no-rounded': !props.rounded,
      'base-card--hover': props.hover,
      'base-card--clickable': props.clickable,
      'base-card--collapsed': isCollapsed.value
    }
  ]
})

const hasHeader = computed(() => {
  return Boolean(props.title || props.subtitle || props.closable || props.collapsible || $slots.header)
})

const hasFooter = computed(() => {
  return Boolean($slots.footer)
})

// Methods
const handleClose = () => {
  emit('close')
}

const toggleCollapse = () => {
  isCollapsed.value = !isCollapsed.value
  emit('collapse', isCollapsed.value)
}

const handleClick = () => {
  if (props.clickable) {
    emit('click')
  }
}
</script>

<style lang="scss" scoped>
.base-card {
  position: relative;
  display: flex;
  flex-direction: column;
  min-width: 0;
  word-wrap: break-word;
  background-color: #fff;
  background-clip: border-box;
  border: 1px solid rgba(0, 0, 0, 0.125);
  border-radius: 0.375rem;
  transition: box-shadow 0.15s ease-in-out;

  // Variants
  &--primary {
    border-color: #007bff;

    .base-card-header {
      background-color: #007bff;
      color: #fff;
    }
  }

  &--secondary {
    border-color: #6c757d;

    .base-card-header {
      background-color: #6c757d;
      color: #fff;
    }
  }

  &--success {
    border-color: #28a745;

    .base-card-header {
      background-color: #28a745;
      color: #fff;
    }
  }

  &--danger {
    border-color: #dc3545;

    .base-card-header {
      background-color: #dc3545;
      color: #fff;
    }
  }

  &--warning {
    border-color: #ffc107;

    .base-card-header {
      background-color: #ffc107;
      color: #fff;
    }
  }

  &--info {
    border-color: #17a2b8;

    .base-card-header {
      background-color: #17a2b8;
      color: #fff;
    }
  }

  &--light {
    border-color: #f8f9fa;
    background-color: #f8f9fa;
  }

  &--dark {
    border-color: #343a40;
    background-color: #343a40;
    color: #fff;
  }

  // Sizes
  &--small {
    .base-card-body {
      padding: 0.75rem;
    }

    .base-card-header,
    .base-card-footer {
      padding: 0.5rem 0.75rem;
    }
  }

  &--large {
    .base-card-body {
      padding: 2rem;
    }

    .base-card-header,
    .base-card-footer {
      padding: 1.5rem 2rem;
    }
  }

  // Shadows
  &--shadow-none {
    box-shadow: none;
  }

  &--shadow-small {
    box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075);
  }

  &--shadow-medium {
    box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
  }

  &--shadow-large {
    box-shadow: 0 1rem 3rem rgba(0, 0, 0, 0.175);
  }

  // States
  &--no-border {
    border: none;
  }

  &--no-rounded {
    border-radius: 0;
  }

  &--hover:hover {
    box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
    transform: translateY(-2px);
  }

  &--clickable {
    cursor: pointer;

    &:hover {
      box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
    }
  }

  &--collapsed {
    .base-card-body {
      display: none;
    }
  }
}

.base-card-header {
  padding: 0.75rem 1.25rem;
  margin-bottom: 0;
  background-color: rgba(0, 0, 0, 0.03);
  border-bottom: 1px solid rgba(0, 0, 0, 0.125);
  border-top-left-radius: calc(0.375rem - 1px);
  border-top-right-radius: calc(0.375rem - 1px);
  display: flex;
  justify-content: space-between;
  align-items: center;

  .card-header-content {
    flex: 1;
  }

  .card-header-actions {
    display: flex;
    gap: 0.25rem;
    margin-left: 1rem;
  }
}

.card-title {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 500;
  line-height: 1.2;
}

.card-subtitle {
  margin: 0.25rem 0 0 0;
  font-size: 0.875rem;
  font-weight: 400;
  color: rgba(255, 255, 255, 0.75);
  line-height: 1.4;
}

.base-card-body {
  flex: 1 1 auto;
  padding: 1.25rem;
}

.base-card-footer {
  padding: 0.75rem 1.25rem;
  background-color: rgba(0, 0, 0, 0.03);
  border-top: 1px solid rgba(0, 0, 0, 0.125);
  border-bottom-left-radius: calc(0.375rem - 1px);
  border-bottom-right-radius: calc(0.375rem - 1px);
}

.collapse-button,
.close-button {
  padding: 0.25rem;
  border: none;
  background: transparent;
  color: inherit;
  cursor: pointer;
  border-radius: 0.25rem;
  transition: background-color 0.15s ease-in-out;

  &:hover {
    background-color: rgba(255, 255, 255, 0.1);
  }

  svg {
    transition: transform 0.2s ease-in-out;
  }
}

// Dark theme support
@media (prefers-color-scheme: dark) {
  .base-card {
    background-color: #343a40;
    border-color: #495057;
    color: #e9ecef;

    &--light {
      background-color: #495057;
      border-color: #6c757d;
      color: #e9ecef;
    }

    &--dark {
      background-color: #212529;
      border-color: #495057;
    }
  }

  .base-card-header {
    background-color: rgba(255, 255, 255, 0.05);
    border-bottom-color: #495057;
  }

  .card-subtitle {
    color: rgba(255, 255, 255, 0.6);
  }

  .base-card-footer {
    background-color: rgba(255, 255, 255, 0.05);
    border-top-color: #495057;
  }
}
</style>