// filepath: frontend/main.js
import axios from 'axios'
import { createPinia } from 'pinia'
import { createApp } from 'vue'

// App raíz
import App from './App.vue'

// Router (Vue 3)
import router from './router/index.js'

// i18n
import i18n from './i18n/index.js'

// Element Plus
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'

// Estilos globales
import './assets/styles/main.scss'

// SweetAlert2
import Swal from 'sweetalert2'
import 'sweetalert2/dist/sweetalert2.min.css'

// VUE-ECHARTS + ECHARTS (Vue 3)
import { BarChart, GaugeChart } from 'echarts/charts'
import {
  GridComponent,
  LegendComponent,
  TitleComponent,
  TooltipComponent
} from 'echarts/components'
import { use as echartsUse } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'

// Registra los módulos que usas de ECharts
echartsUse([
  CanvasRenderer,
  GaugeChart,
  BarChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  TitleComponent
])

// Componentes widgets para páginas legacy (ClimatePage, GroupsPage)
import DataTable from './components/widgets/DataTable.vue'
import FarmlandDisplay from './components/widgets/FarmlandDisplay.vue'
import FilterbarComparative from './components/widgets/FilterbarComparative.vue'
import FilterbarEvolution from './components/widgets/FilterbarEvolution.vue'
import SidebarPage from './components/widgets/SidebarPage.vue'

// Vue ECharts
import VChart from 'vue-echarts'


// Axios / settings / stores
import settings from './globals'
import { useAuthStore } from './stores/auth'

// Crear la aplicación
const app = createApp(App)

// Plugins
app.use(createPinia())
app.use(ElementPlus)
app.use(router)
app.use(i18n)

// Iconos Element Plus
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// Registrar componentes widgets globalmente para páginas legacy
app.component('sidebar-page', SidebarPage)
app.component('farmland-display', FarmlandDisplay)
app.component('data-table', DataTable)
app.component('v-chart', VChart)
app.component('filterbar-evolution', FilterbarEvolution)
app.component('filterbar-comparative', FilterbarComparative)

// Configurar baseURL de axios
axios.defaults.baseURL = settings.URLS.API.BASE
// Configurar interceptor de axios para incluir token
axios.interceptors.request.use(config => {
  const authStore = useAuthStore()
  if (authStore.jwtToken) {
    // Mantén JWT (si tu backend lo espera así)
    config.headers.Authorization = `JWT ${authStore.jwtToken}`
  } else {
    
  }
  
  return config
})

axios.interceptors.response.use(
  response => response,
  error => {
    if (error.response && (error.response.status === 401 || error.response.status === 403)) {
      
      const authStore = useAuthStore()
      authStore.forgetToken()
      window.location.href = '/login'

      // Mostrar mensaje con SweetAlert2
      Swal.fire({
        title: 'Sesión expirada',
        text: 'Su sesión ha expirado. ¿Desea ser redirigido a la página de inicio de sesión?',
        icon: 'warning',
        showCancelButton: false,
        showCloseButton: false,
        confirmButtonColor: '#DD6B55',
        confirmButtonText: 'Sí',
        allowOutsideClick: false
      }).then(() => {
        window.location.href = '/login'
      })
    }
    return Promise.reject(error)
  }
)

app.config.globalProperties.$http = axios
app.config.globalProperties.$axios = axios
// ------------------------------------

// Montar
app.mount('#app')
