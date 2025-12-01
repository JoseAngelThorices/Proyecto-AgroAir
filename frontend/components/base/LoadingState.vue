<template>
  <div class="loading-state">
    <div class="loading-spinner">
      <div class="spinner"></div>
      <p class="loading-text">{{ text }}</p>
    </div>
  </div>
</template>

<script setup>
// Props
defineProps({
  text: {
    type: String,
    default: 'Cargando datos...'
  }
})
</script>

<style lang="scss" scoped>
.loading-state {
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

.loading-spinner {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 24px;
}

.spinner {
  border: 5px solid #e2e8f0;
  border-top: 5px solid #2563eb;
  border-radius: 50%;
  width: 64px;
  height: 64px;
  animation: spin 1s linear infinite;
  box-shadow: 0 6px 16px rgba(37, 99, 235, 0.25);
}

.loading-text {
  color: #2563eb;
  font-size: 1.2em;
  font-weight: 600;
  letter-spacing: 0.02em;
  margin: 0;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* Responsive */
@media (max-width: 767px) {
  .loading-state {
    min-height: 300px;
    margin: 12px 0;
    border-radius: 12px;
  }

  .loading-spinner {
    gap: 20px;
  }

  .spinner {
    width: 48px;
    height: 48px;
    border-width: 4px;
  }

  .loading-text {
    font-size: 1.1em;
  }
}

@media (max-width: 480px) {
  .loading-state {
    min-height: 250px;
    margin: 8px 0;
    border-radius: 8px;
  }

  .loading-spinner {
    gap: 16px;
  }

  .spinner {
    width: 40px;
    height: 40px;
    border-width: 3px;
  }

  .loading-text {
    font-size: 1em;
  }
}

@media (prefers-reduced-motion: reduce) {
  .spinner {
    animation: none;
  }
}
</style>
