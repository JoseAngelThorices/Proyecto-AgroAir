<template>
  <Teleport to="body">
    <Transition name="modal" appear>
      <div v-if="isVisible" class="base-modal-overlay" @click="handleOverlayClick">
        <div
          ref="modalRef"
          :class="modalClasses"
          :style="modalStyles"
          @click.stop
        >
          <div v-if="hasHeader" class="base-modal-header">
            <slot name="header">
              <div class="modal-header-content">
                <h5 v-if="title" class="modal-title">{{ title }}</h5>
                <p v-if="subtitle" class="modal-subtitle">{{ subtitle }}</p>
              </div>
            </slot>

            <div class="modal-header-actions">
              <BaseButton
                v-if="maximizable"
                variant="text"
                size="small"
                @click="toggleMaximize"
                class="maximize-button"
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path v-if="!isMaximized" d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3"></path>
                  <path v-else d="M8 3v3a2 2 0 0 1-2 2H3m18 0h-3a2 2 0 0 1-2-2V3m0 18v-3a2 2 0 0 0 2-2h3M3 16h3a2 2 0 0 0 2 2v3"></path>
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

          <div class="base-modal-body">
            <slot />
          </div>

          <div v-if="hasFooter" class="base-modal-footer">
            <slot name="footer">
              <div class="modal-footer-actions">
                <BaseButton
                  v-if="showCancelButton"
                  variant="secondary"
                  @click="handleCancel"
                >
                  {{ cancelText }}
                </BaseButton>

                <BaseButton
                  v-if="showConfirmButton"
                  :variant="confirmVariant"
                  :loading="loading"
                  @click="handleConfirm"
                >
                  {{ confirmText }}
                </BaseButton>
              </div>
            </slot>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import BaseButton from './BaseButton.vue'

// Props
const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  title: {
    type: String,
    default: ''
  },
  subtitle: {
    type: String,
    default: ''
  },
  size: {
    type: String,
    default: 'medium',
    validator: (value) => ['small', 'medium', 'large', 'fullscreen'].includes(value)
  },
  variant: {
    type: String,
    default: 'default',
    validator: (value) => ['default', 'primary', 'secondary', 'success', 'danger', 'warning', 'info'].includes(value)
  },
  closable: {
    type: Boolean,
    default: true
  },
  maximizable: {
    type: Boolean,
    default: false
  },
  closeOnOverlay: {
    type: Boolean,
    default: true
  },
  closeOnEscape: {
    type: Boolean,
    default: true
  },
  showCancelButton: {
    type: Boolean,
    default: true
  },
  showConfirmButton: {
    type: Boolean,
    default: true
  },
  cancelText: {
    type: String,
    default: 'Cancel'
  },
  confirmText: {
    type: String,
    default: 'Confirm'
  },
  confirmVariant: {
    type: String,
    default: 'primary',
    validator: (value) => ['primary', 'secondary', 'success', 'danger', 'warning', 'info'].includes(value)
  },
  loading: {
    type: Boolean,
    default: false
  },
  width: {
    type: [String, Number],
    default: null
  },
  height: {
    type: [String, Number],
    default: null
  },
  centered: {
    type: Boolean,
    default: true
  },
  scrollable: {
    type: Boolean,
    default: false
  }
})

// Emits
const emit = defineEmits(['update:modelValue', 'open', 'close', 'confirm', 'cancel', 'before-open', 'before-close'])

// Reactive state
const isVisible = ref(false)
const isMaximized = ref(false)
const modalRef = ref(null)

// Computed
const modalClasses = computed(() => {
  return [
    'base-modal',
    `base-modal--${props.size}`,
    `base-modal--${props.variant}`,
    {
      'base-modal--centered': props.centered,
      'base-modal--scrollable': props.scrollable,
      'base-modal--maximized': isMaximized.value
    }
  ]
})

const modalStyles = computed(() => {
  const styles = {}

  if (props.width && !isMaximized.value) {
    styles.width = typeof props.width === 'number' ? `${props.width}px` : props.width
  }

  if (props.height && !isMaximized.value) {
    styles.height = typeof props.height === 'number' ? `${props.height}px` : props.height
  }

  return styles
})

const hasHeader = computed(() => {
  return Boolean(props.title || props.subtitle || props.closable || props.maximizable || $slots.header)
})

const hasFooter = computed(() => {
  return Boolean(props.showCancelButton || props.showConfirmButton || $slots.footer)
})

// Watchers
watch(() => props.modelValue, (newValue) => {
  if (newValue) {
    openModal()
  } else {
    closeModal()
  }
})

// Methods
const openModal = async () => {
  emit('before-open')
  isVisible.value = true
  await nextTick()
  document.body.style.overflow = 'hidden'
  emit('open')
}

const closeModal = async () => {
  emit('before-close')
  isVisible.value = false
  document.body.style.overflow = ''
  emit('close')
  emit('update:modelValue', false)
}

const handleClose = () => {
  if (props.closable) {
    closeModal()
  }
}

const handleConfirm = () => {
  emit('confirm')
}

const handleCancel = () => {
  emit('cancel')
  closeModal()
}

const handleOverlayClick = () => {
  if (props.closeOnOverlay) {
    handleClose()
  }
}

const toggleMaximize = () => {
  isMaximized.value = !isMaximized.value
}

const handleKeydown = (event) => {
  if (event.key === 'Escape' && props.closeOnEscape && props.closable) {
    handleClose()
  }
}

// Lifecycle
onMounted(() => {
  if (props.modelValue) {
    openModal()
  }
  document.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  document.removeEventListener('keydown', handleKeydown)
  document.body.style.overflow = ''
})

// Expose methods
defineExpose({
  open: openModal,
  close: closeModal,
  toggleMaximize
})
</script>

<style lang="scss" scoped>
.base-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1050;
  padding: 1rem;
}

.base-modal {
  position: relative;
  display: flex;
  flex-direction: column;
  background-color: #fff;
  border-radius: 0.5rem;
  box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
  max-height: 90vh;
  max-width: 90vw;
  overflow: hidden;

  // Sizes
  &--small {
    width: 300px;
  }

  &--medium {
    width: 500px;
  }

  &--large {
    width: 800px;
  }

  &--fullscreen {
    width: 100vw;
    height: 100vh;
    max-width: none;
    max-height: none;
    border-radius: 0;
  }

  // Variants
  &--primary {
    .base-modal-header {
      background-color: #007bff;
      color: #fff;
    }
  }

  &--secondary {
    .base-modal-header {
      background-color: #6c757d;
      color: #fff;
    }
  }

  &--success {
    .base-modal-header {
      background-color: #28a745;
      color: #fff;
    }
  }

  &--danger {
    .base-modal-header {
      background-color: #dc3545;
      color: #fff;
    }
  }

  &--warning {
    .base-modal-header {
      background-color: #ffc107;
      color: #000;
    }
  }

  &--info {
    .base-modal-header {
      background-color: #17a2b8;
      color: #fff;
    }
  }

  // States
  &--centered {
    margin: auto;
  }

  &--scrollable {
    .base-modal-body {
      overflow-y: auto;
    }
  }

  &--maximized {
    width: 100vw !important;
    height: 100vh !important;
    max-width: none !important;
    max-height: none !important;
    border-radius: 0 !important;
  }
}

.base-modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 1.5rem;
  border-bottom: 1px solid #dee2e6;

  .modal-header-content {
    flex: 1;
  }

  .modal-header-actions {
    display: flex;
    gap: 0.25rem;
    margin-left: 1rem;
  }
}

.modal-title {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 500;
  line-height: 1.2;
}

.modal-subtitle {
  margin: 0.25rem 0 0 0;
  font-size: 0.875rem;
  color: rgba(0, 0, 0, 0.6);
  line-height: 1.4;
}

.base-modal-body {
  flex: 1 1 auto;
  padding: 1.5rem;
  overflow-y: auto;
}

.base-modal-footer {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding: 1rem 1.5rem;
  border-top: 1px solid #dee2e6;
  gap: 0.5rem;
}

.modal-footer-actions {
  display: flex;
  gap: 0.5rem;
}

.close-button,
.maximize-button {
  padding: 0.25rem;
  border: none;
  background: transparent;
  color: inherit;
  cursor: pointer;
  border-radius: 0.25rem;
  transition: background-color 0.15s ease-in-out;

  &:hover {
    background-color: rgba(0, 0, 0, 0.1);
  }
}

// Modal transitions
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .base-modal,
.modal-leave-active .base-modal {
  transition: transform 0.3s ease;
}

.modal-enter-from .base-modal,
.modal-leave-to .base-modal {
  transform: scale(0.9) translateY(-20px);
}

// Dark theme support
@media (prefers-color-scheme: dark) {
  .base-modal {
    background-color: #343a40;
    color: #e9ecef;
  }

  .base-modal-header {
    border-bottom-color: #495057;
  }

  .modal-subtitle {
    color: rgba(255, 255, 255, 0.6);
  }

  .base-modal-footer {
    border-top-color: #495057;
  }

  .close-button:hover,
  .maximize-button:hover {
    background-color: rgba(255, 255, 255, 0.1);
  }
}
</style>