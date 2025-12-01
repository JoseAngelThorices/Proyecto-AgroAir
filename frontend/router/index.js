// filepath: frontend/router/index.js
// Migrado de Vue 2 Router a Vue 3 Router

import { createRouter, createWebHistory } from 'vue-router'
// import store from '../store'  // Comentado temporalmente

// Importar componentes
import Login from '@/components/users/Login.vue'
import Logout from '@/components/users/Logout.vue'

import ClimatePage from '@/components/pages/ClimatePage.vue'
import FarmlandPage from '@/components/pages/FarmlandPage.vue'
import FarmlandSelectionView from '@/views/FarmlandSelectionView/FarmlandSelectionView.vue'
import GroupsPage from '@/components/pages/GroupsPage.vue'
import IndicatorsPage from '@/components/pages/IndicatorsPage.vue'
import PageNotFound from '@/components/pages/PageNotFound.vue'
import ReportsPage from '@/components/pages/ReportsPage.vue'
import SensorsView from '@/views/SensorsView/SensorsView.vue'
import RiegoIndicatorsPage from '../components/pages/indicators/RiegoIndicatorsPage.vue'

// import FarmlandService from '@/services/farmlands';  // Revisar después

const routes = [
  {
    path: '/',
    name: 'home',
    redirect: '/farmland-selection'
  },
  {
    path: '/login',
    name: 'login',
    component: Login,
    meta: { hideChrome: true }
  },
  {
    path: '/logout',
    name: 'logout',
    component: Logout
  },
  {
    path: '/farmland-selection',
    name: 'farmland-selection',
    component: FarmlandSelectionView
  },
  {
    path: '/farmland/:farmland?',
    name: 'farmland',
    component: FarmlandPage
  },
  {
    path: '/farmland/:farmland/zones/:zone/indicator',
    name: 'farmland-zone-indicator',
    component: IndicatorsPage
  },
  {
    path: '/climate/:farmland?',
    name: 'climate',
    component: ClimatePage
  },
  {
    path: '/sensors/:farmland?',
    name: 'sensors',
    component: SensorsView
  },
  {
    path: '/groups/:farmland?/:group?',
    name: 'groups',
    component: GroupsPage
  },
  {
    path: '/reports/:farmland?',
    name: 'reports',
    component: ReportsPage
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: PageNotFound
  },
  {
    path: '/riego/:farmland?/:zone?',
    name: 'riego',
    component: RiegoIndicatorsPage
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Guards y middleware después de verificar que funciona básicamente
/*
router.beforeEach((to, from, next) => {
  // Migrar guards aquí después
  next()
})
*/

export default router
