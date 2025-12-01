
// filepath: frontend/utils/formatters.js

/**
 * Utilidades de formato para reemplazar filters de Vue 2
 * Generado automáticamente durante migración a Vue 3
 */

/**
 * Formatear moneda
 */
export function formatCurrency(value, currency = 'EUR', locale = 'es-ES') {
  if (value === null || value === undefined || isNaN(value)) return '-';
  
  return new Intl.NumberFormat(locale, {
    style: 'currency',
    currency: currency,
    minimumFractionDigits: 2
  }).format(value);
}

/**
 * Formatear fecha
 */
export function formatDate(value, format = 'dd/MM/yyyy') {
  if (!value) return '-';
  
  const date = new Date(value);
  if (isNaN(date.getTime())) return '-';
  
  // Formato básico DD/MM/YYYY
  if (format === 'dd/MM/yyyy') {
    const day = date.getDate().toString().padStart(2, '0');
    const month = (date.getMonth() + 1).toString().padStart(2, '0');
    const year = date.getFullYear();
    return `${day}/${month}/${year}`;
  }
  
  return date.toLocaleDateString('es-ES');
}

/**
 * Formatear fecha y hora
 */
export function formatDateTime(value) {
  if (!value) return '-';
  
  const date = new Date(value);
  if (isNaN(date.getTime())) return '-';
  
  return date.toLocaleString('es-ES');
}

/**
 * Formatear porcentaje
 */
export function formatPercentage(value, decimals = 1) {
  if (value === null || value === undefined || isNaN(value)) return '-';
  
  return `${(value * 100).toFixed(decimals)}%`;
}

/**
 * Formatear número
 */
export function formatNumber(value, decimals = 0) {
  if (value === null || value === undefined || isNaN(value)) return '-';
  
  return new Intl.NumberFormat('es-ES', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals
  }).format(value);
}

/**
 * Capitalizar primera letra
 */
export function capitalize(str) {
  if (!str) return '';
  return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
}

/**
 * Truncar texto
 */
export function truncateText(str, length = 50) {
  if (!str) return '';
  return str.length > length ? str.substring(0, length) + '...' : str;
}

/**
 * Objeto con todos los formatters para importación global
 */
export const formatters = {
  formatCurrency,
  formatDate,
  formatDateTime,
  formatPercentage,
  formatNumber,
  capitalize,
  truncateText
};

export default formatters;
