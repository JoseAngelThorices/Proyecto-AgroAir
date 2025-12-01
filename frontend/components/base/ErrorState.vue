<template>
  <div class="error-state">
    <div class="error-content">
      <div class="error-icon">{{ icon }}</div>
      <div class="error-text">
        <h3>{{ title }}</h3>
        <p>{{ message }}</p>
        <div v-if="showRetry" class="error-actions">
          <button @click="handleRetry" class="retry-btn">
            {{ retryText }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
// Props
const props = defineProps({
  icon: {
    type: String,
    default: '❌'
  },
  title: {
    type: String,
    default: 'Error al cargar los datos'
  },
  message: {
    type: String,
    default: 'Intenta cambiar el rango de fechas o actualizar.'
  },
  showRetry: {
    type: Boolean,
    default: false
  },
  retryText: {
    type: String,
    default: 'Reintentar'
  }
})

// Emits
const emit = defineEmits(['retry'])

// Methods
const handleRetry = () => {
  emit('retry')
}
</script>

<style lang="scss" scoped>
.error-state {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 400px;
  background: linear-gradient(145deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 16px;
  margin: 20px 0;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  border: 1px solid #e2e8f0;
}

.error-content {
  text-align: center;
  max-width: 500px;
  padding: 48px 24px;
}

.error-icon {
  font-size: 80px;
  margin-bottom: 24px;
  opacity: 0.7;
}

.error-text h3 {
  color: #dc3545;
  margin: 0 0 16px 0;
  font-size: 1.6em;
  font-weight: 600;
  letter-spacing: 0.02em;
}

.error-text p {
  color: #64748b;
  margin: 0 0 24px 0;
  font-size: 1.1em;
  line-height: 1.6;
}

.error-actions {
  display: flex;
  justify-content: center;
}

.retry-btn {
  padding: 12px 24px;
  background: linear-gradient(135deg, #dc3545 0%, #c82333 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1em;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(220, 53, 69, 0.3);
}

.retry-btn:hover {
  background: linear-gradient(135deg, #c82333 0%, #bd2130 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(220, 53, 69, 0.4);
}

/* Responsive */
@media (max-width: 767px) {
  .error-state {
    min-height: 300px;
    margin: 12px 0;
    border-radius: 12px;
  }

  .error-content {
    padding: 32px 16px;
  }

  .error-icon {
    font-size: 60px;
    margin-bottom: 20px;
  }

  .error-text h3 {
    font-size: 1.4em;
  }

  .error-text p {
    font-size: 1em;
  }

  .retry-btn {
    padding: 10px 20px;
    font-size: 0.95em;
  }
}

@media (max-width: 480px) {
  .error-state {
    min-height: 250px;
    margin: 8px 0;
    border-radius: 8px;
  }

  .error-content {
    padding: 24px 12px;
  }

  .error-icon {
    font-size: 48px;
    margin-bottom: 16px;
  }

  .error-text h3 {
    font-size: 1.2em;
    margin-bottom: 8px;
  }

  .error-text p {
    font-size: 0.95em;
    line-height: 1.4;
  }

  .retry-btn {
    padding: 8px 16px;
    font-size: 0.9em;
  }
}

@media (prefers-reduced-motion: reduce) {
  .retry-btn {
    transition: none;
  }

  .retry-btn:hover {
    transform: none;
  }
}
</style>
