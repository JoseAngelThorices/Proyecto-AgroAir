import { onMounted, onBeforeUnmount, ref, nextTick } from 'vue'

/**
 * Evita reflow del layout. Si {safe:true}, tocamos estilos
 * después de 1 frame de margen.
 */
export function useFullScreenLayout(opts = { safe: false }) {
  const originalBodyPadding = ref('')

  onMounted(() => {
    if (opts.safe) {
      // esperamos a que Vue pinte y luego a un frame del navegador
      nextTick(() => {
        requestAnimationFrame(() => {
          originalBodyPadding.value = document.body.style.paddingBottom || ''
          document.body.style.paddingBottom = '0px'
          const app = document.getElementById('app')
          if (app) app.style.paddingBottom = ''
        })
      })
    } else {
      originalBodyPadding.value = document.body.style.paddingBottom || ''
      document.body.style.paddingBottom = '0px'
      const app = document.getElementById('app')
      if (app) app.style.paddingBottom = ''
    }
  })

  onBeforeUnmount(() => {
    document.body.style.paddingBottom = originalBodyPadding.value
  })
}
