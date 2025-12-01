<template>
  <div id="app" :class="{ 
    'overlay-open': sidebarVisible,
    'farmland-page': route.name === 'farmland'
  }">
    <!-- Chrome (header + sidebar + backdrop) solo si showChrome -->
    <Header v-if="showChrome" @open-sidebar="openSidebar" />

    <transition name="fade">
      <div
        v-if="showChrome && sidebarVisible"
        class="backdrop"
        @click="closeSidebar"
      />
    </transition>

    <BarraLateral
      v-if="showChrome"
      :visible="sidebarVisible"
      @close="closeSidebar"
    />

    <main v-if="showChrome" class="site-main">
      <router-view />
    </main>
    
    <!-- Router view sin chrome para páginas como login -->
    <router-view v-if="!showChrome" />
    
    <site-footer v-if="showChrome" />
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import BarraLateral from '@/layout/BarraLateral/BarraLateral.vue'
import SiteFooter from '@/layout/Footer/Footer.vue';
import Header from '@/layout/Header/Header.vue';
import authenticationService from './services/authentication';
import farmlandsService from './services/farmlands';
import { useAuthStore } from './stores/auth';

// Composition API setup
const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

// Reactive data
const sidebarVisible = ref(false)
const farmlandsLoaded = ref(false)
const farmlandsLoading = ref(false)
const loadAttempts = ref(0)
const MAX_LOAD_ATTEMPTS = 3

// Computed properties
const showChrome = computed(() => {
  return !route.meta.hideChrome
})

// Methods
const openSidebar = () => { 
  sidebarVisible.value = true 
}

const closeSidebar = () => { 
  sidebarVisible.value = false 
}

/**
 * Carga información del usuario autenticado
 */
const loadUserInfo = async () => {
  try {
    await authenticationService.getUserInfo()
  } catch (error) {
    console.error('Error loading user info:', error)
  }
}

/**
 * Carga las fincas con retry automático
 */
const loadFarmlands = async (forceReload = false) => {
  // Evitar múltiples cargas simultáneas
  if (farmlandsLoading.value && !forceReload) {
    return
  }

  // Si ya están cargadas y no es forzado, skip
  if (farmlandsLoaded.value && !forceReload) {
    return
  }

  loadAttempts.value++

  farmlandsLoading.value = true

  try {
    await farmlandsService.fetchAllFarmlands()
    farmlandsLoaded.value = true
    loadAttempts.value = 0

    // Redirigir a farmland-selection si estamos en home
    if (route.path === '/' || route.name === 'home') {
      router.push('/farmland-selection')
    }
  } catch (error) {

    // Retry automático si no hemos alcanzado el máximo de intentos
    if (loadAttempts.value < MAX_LOAD_ATTEMPTS) {
      const retryDelay = loadAttempts.value * 1000 // 1s, 2s, 3s
      
      setTimeout(() => {
        loadFarmlands(true)
      }, retryDelay)
    } else {
      
      // Si hay error de autenticación, redirigir al login
      if (error.response?.status === 401 || error.response?.status === 403) {
        authStore.forgetToken()
        router.push('/login')
      }
    }
  } finally {
    farmlandsLoading.value = false
  }
}

/**
 * Watcher para cargar fincas cuando el usuario se autentica
 */
watch(() => authStore.isAuthenticated, (isAuth) => {
  if (isAuth && !farmlandsLoaded.value) {
    loadUserInfo() // Cargar info del usuario
    loadFarmlands()
  }
}, { immediate: true })

/**
 * Watcher para recargar fincas cuando cambia la ruta desde login
 */
watch(() => route.path, (newPath, oldPath) => {
  // Si venimos de login y vamos a home/farmland-selection, asegurar carga de fincas
  if (oldPath === '/login' && (newPath === '/' || newPath === '/farmland-selection')) {
    // Dar tiempo a que el token se guarde completamente
    setTimeout(() => {
      loadFarmlands(true)
    }, 200)
  }
})

// Lifecycle hooks
onMounted(() => {
  // Solo cargar fincas si estamos autenticados
  if (authStore.isAuthenticated && authStore.jwtToken) {
    loadFarmlands()
  } else {
    // Si no estamos autenticados y no estamos en login, redirigir
    if (route.path !== '/login') {
      router.push('/login')
    }
  }
})
</script>

