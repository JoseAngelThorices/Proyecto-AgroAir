// filepath: frontend/composables/useSwal.js
import Swal from 'sweetalert2'

// Configuración base de SweetAlert2
const baseConfig = {
  confirmButtonColor: '#409EFF',
  cancelButtonColor: '#909399',
  customClass: {
    confirmButton: 'el-button el-button--primary',
    cancelButton: 'el-button el-button--default'
  }
}

// Composable para usar SweetAlert2
export function useSwal() {
  // Mostrar mensaje de éxito
  const showSuccess = (message, title = 'Éxito') => {
    return Swal.fire({
      ...baseConfig,
      icon: 'success',
      title,
      text: message,
      timer: 3000,
      timerProgressBar: true
    })
  }

  // Mostrar mensaje de error
  const showError = (message, title = 'Error') => {
    return Swal.fire({
      ...baseConfig,
      icon: 'error',
      title,
      text: message
    })
  }

  // Mostrar mensaje de advertencia
  const showWarning = (message, title = 'Advertencia') => {
    return Swal.fire({
      ...baseConfig,
      icon: 'warning',
      title,
      text: message
    })
  }

  // Mostrar confirmación
  const showConfirm = (message, title = 'Confirmar', confirmText = 'Sí', cancelText = 'Cancelar') => {
    return Swal.fire({
      ...baseConfig,
      icon: 'question',
      title,
      text: message,
      showCancelButton: true,
      confirmButtonText: confirmText,
      cancelButtonText: cancelText
    })
  }

  // Mostrar loading
  const showLoading = (message = 'Cargando...') => {
    return Swal.fire({
      title: message,
      allowOutsideClick: false,
      allowEscapeKey: false,
      showConfirmButton: false,
      didOpen: () => {
        Swal.showLoading()
      }
    })
  }

  // Cerrar cualquier modal abierto
  const close = () => {
    Swal.close()
  }

  return {
    showSuccess,
    showError,
    showWarning,
    showConfirm,
    showLoading,
    close,
    // Instancia directa de Swal para casos avanzados
    Swal
  }
}