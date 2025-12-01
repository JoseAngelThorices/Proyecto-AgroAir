<template>
  <Transition name="alert" appear>
    <div
      v-if="isVisible"
      :class="alertClasses"
      role="alert"
    >
      <div class="alert-content">
        <div v-if="hasIcon" class="alert-icon">
          <slot name="icon">
            <component :is="iconComponent" :size="16" />
          </slot>
        </div>

        <div class="alert-body">
          <div v-if="title" class="alert-title">
            {{ title }}
          </div>

          <div class="alert-message">
            <slot>{{ message }}</slot>
          </div>
        </div>

        <div v-if="dismissible" class="alert-actions">
          <BaseButton
            variant="text"
            size="small"
            @click="dismiss"
            class="dismiss-button"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </BaseButton>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import BaseButton from './BaseButton.vue'

// Icon components (simplified inline SVGs)
const CheckCircleIcon = {
  template: `
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
      <polyline points="22,4 12,14.01 9,11.01"></polyline>
    </svg>
  `
}

const XCircleIcon = {
  template: `
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <circle cx="12" cy="12" r="10"></circle>
      <line x1="15" y1="9" x2="9" y2="15"></line>
      <line x1="9" y1="9" x2="15" y2="15"></line>
    </svg>
  `
}

const AlertTriangleIcon = {
  template: `
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path>
      <line x1="12" y1="9" x2="12" y2="13"></line>
      <line x1="12" y1="17" x2="12.01" y2="17"></line>
    </svg>
  `
}

const InfoIcon = {
  template: `
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <circle cx="12" cy="12" r="10"></circle>
      <line x1="12" y1="16" x2="12" y2="12"></line>
      <line x1="12" y1="8" x2="12.01" y2="8"></line>
    </svg>
  `
}

// Props
const props = defineProps({
  modelValue: {
    type: Boolean,
    default: true
  },
  variant: {
    type: String,
    default: 'info',
    validator: (value) => ['primary', 'secondary', 'success', 'danger', 'warning', 'info', 'light', 'dark'].includes(value)
  },
  title: {
    type: String,
    default: ''
  },
  message: {
    type: String,
    default: ''
  },
  dismissible: {
    type: Boolean,
    default: false
  },
  showIcon: {
    type: Boolean,
    default: true
  },
  duration: {
    type: Number,
    default: 0
  }
})

// Emits
const emit = defineEmits(['update:modelValue', 'dismiss'])

// Reactive state
const isVisible = ref(props.modelValue)
let autoHideTimer = null

// Computed
const alertClasses = computed(() => {
  return [
    'base-alert',
    `base-alert--${props.variant}`,
    {
      'dismissible': props.dismissible
    }
  ]
})

const hasIcon = computed(() => {
  return props.showIcon && (props.variant !== 'light' && props.variant !== 'dark')
})

const iconComponent = computed(() => {
  switch (props.variant) {
    case 'success':
      return CheckCircleIcon
    case 'danger':
      return XCircleIcon
    case 'warning':
      return AlertTriangleIcon
    case 'info':
    default:
      return InfoIcon
  }
})

// Methods
const dismiss = () => {
  isVisible.value = false
  emit('update:modelValue', false)
  emit('dismiss')
  clearAutoHideTimer()
}

const show = () => {
  isVisible.value = true
  emit('update:modelValue', true)
  setupAutoHide()
}

const setupAutoHide = () => {
  if (props.duration > 0) {
    clearAutoHideTimer()
    autoHideTimer = setTimeout(() => {
      dismiss()
    }, props.duration)
  }
}

const clearAutoHideTimer = () => {
  if (autoHideTimer) {
    clearTimeout(autoHideTimer)
    autoHideTimer = null
  }
}

// Watchers
watch(() => props.modelValue, (newValue) => {
  isVisible.value = newValue
  if (newValue) {
    setupAutoHide()
  } else {
    clearAutoHideTimer()
  }
})

// Lifecycle
setupAutoHide()

// Expose methods
defineExpose({
  show,
  dismiss
})
</script>

<style lang="scss" scoped>
.base-alert {
  position: relative;
  padding: 0.75rem 1rem;
  margin-bottom: 1rem;
  border: 1px solid transparent;
  border-radius: 0.375rem;
  display: flex;
  align-items: flex-start;

  // Variants
  &--primary {
    color: #004085;
    background-color: #cce5ff;
    border-color: #b8daff;
  }

  &--secondary {
    color: #383d41;
    background-color: #e2e3e5;
    border-color: #d6d8db;
  }

  &--success {
    color: #155724;
    background-color: #d4edda;
    border-color: #c3e6cb;
  }

  &--danger {
    color: #721c24;
    background-color: #f8d7da;
    border-color: #f5c6cb;
  }

  &--warning {
    color: #856404;
    background-color: #fff3cd;
    border-color: #ffeaa7;
  }

  &--info {
    color: #0c5460;
    background-color: #d1ecf1;
    border-color: #bee5eb;
  }

  &--light {
    color: #818182;
    background-color: #fefefe;
    border-color: #fdfdfe;
  }

  &--dark {
    color: #1b1e21;
    background-color: #d6d8d9;
    border-color: #c6c8ca;
  }
}

.alert-content {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  width: 100%;
}

.alert-icon {
  flex-shrink: 0;
  margin-top: 0.125rem;
  color: inherit;
  opacity: 0.8;
}

.alert-body {
  flex: 1;
}

.alert-title {
  font-weight: 600;
  margin-bottom: 0.25rem;
  line-height: 1.2;
}

.alert-message {
  line-height: 1.4;

  &:only-child {
    margin: 0;
  }
}

.alert-actions {
  flex-shrink: 0;
  margin-left: 0.5rem;
}

.dismiss-button {
  padding: 0.125rem;
  border: none;
  background: transparent;
  color: inherit;
  cursor: pointer;
  border-radius: 0.25rem;
  opacity: 0.7;
  transition: opacity 0.15s ease-in-out;

  &:hover {
    opacity: 1;
    background-color: rgba(0, 0, 0, 0.1);
  }
}

// Alert transitions
.alert-enter-active,
.alert-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.alert-enter-from,
.alert-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

// Dark theme support
@media (prefers-color-scheme: dark) {
  .base-alert {
    &--primary {
      color: #b8daff;
      background-color: rgba(0, 123, 255, 0.1);
      border-color: rgba(0, 123, 255, 0.2);
    }

    &--secondary {
      color: #d6d8db;
      background-color: rgba(108, 117, 125, 0.1);
      border-color: rgba(108, 117, 125, 0.2);
    }

    &--success {
      color: #c3e6cb;
      background-color: rgba(40, 167, 69, 0.1);
      border-color: rgba(40, 167, 69, 0.2);
    }

    &--danger {
      color: #f5c6cb;
      background-color: rgba(220, 53, 69, 0.1);
      border-color: rgba(220, 53, 69, 0.2);
    }

    &--warning {
      color: #ffeaa7;
      background-color: rgba(255, 193, 7, 0.1);
      border-color: rgba(255, 193, 7, 0.2);
    }

    &--info {
      color: #bee5eb;
      background-color: rgba(23, 162, 184, 0.1);
      border-color: rgba(23, 162, 184, 0.2);
    }

    &--light {
      color: #e9ecef;
      background-color: rgba(248, 249, 250, 0.1);
      border-color: rgba(248, 249, 250, 0.2);
    }

    &--dark {
      color: #e9ecef;
      background-color: rgba(52, 58, 64, 0.1);
      border-color: rgba(52, 58, 64, 0.2);
    }
  }

  .dismiss-button:hover {
    background-color: rgba(255, 255, 255, 0.1);
  }
}
</style>