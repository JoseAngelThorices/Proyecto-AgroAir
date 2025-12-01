<template>
  <main class="error-view">
    <section class="error-layout">
      <!-- Bloque visual del 404 -->
      <div class="error-graphic">
        <span class="error-code">404</span>
        <span class="error-badge">Oops…</span>
      </div>

      <!-- Título y subtítulo -->
      <header class="error-title">
        <h1>Página no encontrada</h1>
        <p>No hemos podido localizar la página que estabas buscando.</p>
      </header>

      <!-- Descripción -->
      <p class="error-description">
        Es posible que el enlace haya caducado, que la dirección esté mal escrita
        o que la página se haya movido a otro lugar.
      </p>

      <!-- Acciones principales -->
      <div class="error-actions">
        <button class="error-btn error-btn--primary" @click="goHome">
          Volver al inicio
        </button>

        <button class="error-btn error-btn--ghost" @click="goBack">
          Volver atrás
        </button>
      </div>

      <!-- Información extra / contacto -->
      <footer class="error-redirect">
        <p>
          Si crees que se trata de un error, escríbenos al
          <a href="mailto:soporte@agroair.com">644010320</a>.
        </p>
      </footer>
    </section>
  </main>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const goHome = () => {
  // Ajusta el nombre de la ruta a la tuya real (por ejemplo "Dashboard", "Home", etc.)
  router.push({ name: 'home' })
}

const goBack = () => {
  if (window.history.length > 1) {
    router.back()
  } else {
    goHome()
  }
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/views/PageNoFoundView/index.scss' as *;
</style>
