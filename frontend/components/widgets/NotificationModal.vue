<template>
  <transition name="notification-fade" appear>
    <div v-if="show" class="notification-overlay" @click="close">
      <div class="notification-container" @click.stop>
        <div class="notification-content" :class="notificationType">
          <div class="notification-icon">
            <span v-if="type === 'success'">✅</span>
            <span v-else-if="type === 'error'">❌</span>
            <span v-else>ℹ️</span>
          </div>
          <div class="notification-text">
            <h3 class="notification-title">{{ title }}</h3>
            <p class="notification-message">{{ message }}</p>
          </div>
          <button class="notification-close" @click="close" aria-label="Cerrar notificación">
            ✕
          </button>
        </div>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { computed, watch } from 'vue';

// Props
const props = defineProps({
  show: {
    type: Boolean,
    default: false
  },
  type: {
    type: String,
    default: 'info',
    validator: value => ['success', 'error', 'info'].includes(value)
  },
  title: {
    type: String,
    default: ''
  },
  message: {
    type: String,
    default: ''
  },
  autoClose: {
    type: Boolean,
    default: true
  },
  duration: {
    type: Number,
    default: 4000
  }
});

// Emits
const emit = defineEmits(['close']);

// Computed
const notificationType = computed(() => `notification-${props.type}`);

// Methods
const close = () => {
  emit('close');
};

// Watchers
watch(() => props.show, (newVal) => {
  if (newVal && props.autoClose) {
    setTimeout(() => {
      close();
    }, props.duration);
  }
});
</script>

<style scoped>
.notification-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  animation: overlayFadeIn 0.3s ease-out;
}

@keyframes overlayFadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.notification-container {
  max-width: 90%;
  width: 500px;
  animation: notificationSlideIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
}

@keyframes notificationSlideIn {
  from {
    transform: translateY(-50px) scale(0.9);
    opacity: 0;
  }
  to {
    transform: translateY(0) scale(1);
    opacity: 1;
  }
}

.notification-content {
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 20px;
  padding: 32px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: flex-start;
  gap: 20px;
  position: relative;
  overflow: hidden;
}

.notification-content::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #2563eb, #3b82f6);
}

.notification-success::before {
  background: linear-gradient(90deg, #059669, #10b981);
}

.notification-error::before {
  background: linear-gradient(90deg, #dc2626, #ef4444);
}

.notification-info::before {
  background: linear-gradient(90deg, #2563eb, #3b82f6);
}

.notification-icon {
  font-size: 32px;
  flex-shrink: 0;
  margin-top: 4px;
}

.notification-text {
  flex: 1;
  min-width: 0;
}

.notification-title {
  margin: 0 0 8px 0;
  font-size: 1.25em;
  font-weight: 700;
  color: #1e293b;
  letter-spacing: 0.02em;
}

.notification-message {
  margin: 0;
  color: #64748b;
  font-size: 1em;
  line-height: 1.6;
  font-weight: 500;
}

.notification-close {
  background: none;
  border: none;
  font-size: 20px;
  color: #94a3b8;
  cursor: pointer;
  padding: 4px;
  border-radius: 6px;
  transition: all 0.2s ease;
  flex-shrink: 0;
  margin-top: -4px;
}

.notification-close:hover {
  background: rgba(148, 163, 184, 0.1);
  color: #475569;
  transform: scale(1.1);
}

/* Animaciones de entrada/salida */
.notification-fade-enter-active,
.notification-fade-leave-active {
  transition: opacity 0.3s ease;
}

.notification-fade-enter,
.notification-fade-leave-to {
  opacity: 0;
}

.notification-fade-enter .notification-container,
.notification-fade-leave-to .notification-container {
  transform: translateY(-20px) scale(0.95);
}

/* Responsivo */
@media (max-width: 768px) {
  .notification-content {
    padding: 24px 20px;
    flex-direction: column;
    text-align: center;
    gap: 16px;
  }

  .notification-icon {
    font-size: 28px;
    margin-top: 0;
  }

  .notification-title {
    font-size: 1.1em;
  }

  .notification-message {
    font-size: 0.95em;
  }

  .notification-close {
    position: absolute;
    top: 12px;
    right: 12px;
    margin-top: 0;
  }
}

@media (max-width: 480px) {
  .notification-container {
    max-width: 95%;
  }

  .notification-content {
    padding: 20px 16px;
  }

  .notification-title {
    font-size: 1em;
  }

  .notification-message {
    font-size: 0.9em;
  }
}

/* Animación de pulso para el icono de éxito */
.notification-success .notification-icon {
  animation: successPulse 0.6s ease-out;
}

@keyframes successPulse {
  0% {
    transform: scale(0.8);
    opacity: 0;
  }
  50% {
    transform: scale(1.2);
  }
  100% {
    transform: scale(1);
    opacity: 1;
  }
}

/* Animación de sacudida para el icono de error */
.notification-error .notification-icon {
  animation: errorShake 0.5s ease-out;
}

@keyframes errorShake {
  0%, 100% {
    transform: translateX(0);
  }
  25% {
    transform: translateX(-5px);
  }
  75% {
    transform: translateX(5px);
  }
}
</style>