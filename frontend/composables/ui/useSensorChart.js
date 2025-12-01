import { nextTick, ref } from 'vue'

export function useSensorChart() {
  // ===== STATE =====
  const chartsReady = ref(false)

  // ===== METHODS =====

  /**
   * Establece el estado de chartsReady
   */
  const setChartsReady = (ready) => {
    chartsReady.value = ready
  }

  /**
   * Limpia el estado de charts
   */
  const clearCharts = () => {
    chartsReady.value = false
  }

  /**
   * Optimiza los gráficos para dispositivos móviles
   */
  const optimizeChartsForMobile = () => {
    if (window.innerWidth > 767) return

    nextTick(() => {
      const chartElements = document.querySelectorAll('.modern-chart')
      chartElements.forEach((element) => {
        const instance = getChartInstance(element)
        if (instance) {
          instance.setOption({
            grid: { 
              left: '15%', 
              right: '10%', 
              top: '15%', 
              bottom: '0%',
              containLabel: true 
            },
            yAxis: {
              axisLabel: {
                fontSize: 10,
                margin: 8,
                rotate: 0,
                showMaxLabel: true,
                showMinLabel: true,
                overflow: 'none'
              }
            },
            xAxis: { 
              axisLabel: { 
                fontSize: 9, 
                rotate: 45, 
                margin: 8 
              } 
            }
          }, { merge: true })
        }
      })
    })
  }

  /**
   * Obtiene la instancia de ECharts de un elemento
   */
  const getChartInstance = (element) => {
    if (element && element.__vue__ && element.__vue__.getEchartsInstance) {
      return element.__vue__.getEchartsInstance()
    }
    return null
  }

  /**
   * Redimensiona todos los gráficos
   */
  const resizeAllCharts = () => {
    const chartElements = document.querySelectorAll('.modern-chart')
    chartElements.forEach((element) => {
      const instance = getChartInstance(element)
      if (instance) {
        try {
          instance.resize()
        } catch (err) {
          // Error resizing chart
        }
      }
    })
  }

  /**
   * Inicializa optimizaciones de gráficos
   */
  const initializeChartOptimizations = () => {
    // Optimizar en mount
    nextTick(() => {
      optimizeChartsForMobile()
    })

    // Optimizar en resize
    const handleResize = () => {
      setTimeout(() => {
        optimizeChartsForMobile()
        resizeAllCharts()
      }, 100)
    }

    window.addEventListener('resize', handleResize)

    // Cleanup
    return () => {
      window.removeEventListener('resize', handleResize)
    }
  }

  // ===== RETURN =====
  return {
    // State
    chartsReady,

    // Methods
    setChartsReady,
    clearCharts,
    optimizeChartsForMobile,
    resizeAllCharts,
    getChartInstance,
    initializeChartOptimizations
  }
}