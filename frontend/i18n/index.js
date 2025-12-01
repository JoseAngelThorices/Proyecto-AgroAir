import { createI18n } from 'vue-i18n'
import en from './en.js'
import es from './es.js'

const messages = {
  es,
  en
}

// Configuración de i18n para Vue 3
const i18n = createI18n({
  legacy: false, // Para usar Composition API
  locale: 'es', // idioma por defecto
  fallbackLocale: 'en',
  messages,
  globalInjection: true // Para permitir this.$t en templates
})

export default i18n