
// filepath: frontend/plugins/formatters.js

import { formatters } from '@/utils/formatters';

/**
 * Plugin para agregar formatters globalmente en Vue 3
 * Uso: app.use(FormattersPlugin)
 */
export default {
  install(app) {
    // Agregar formatters como propiedades globales
    Object.entries(formatters).forEach(([name, formatter]) => {
      app.config.globalProperties[`$${name}`] = formatter;
    });
    
    // También como provide para Composition API
    app.provide('formatters', formatters);
  }
};
