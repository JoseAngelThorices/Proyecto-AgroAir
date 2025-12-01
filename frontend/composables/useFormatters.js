
// filepath: frontend/composables/useFormatters.js

import { inject } from 'vue';
import { formatters } from '@/utils/formatters';

/**
 * Composable para usar formatters en Composition API
 */
export function useFormatters() {
  // Intentar obtener desde provide, sino usar importación directa
  const providedFormatters = inject('formatters', null);
  
  return providedFormatters || formatters;
}

export default useFormatters;
