/**
 * Builder para opciones de gráficos tipo histogram
 * Función pura que retorna configuración ECharts básica
 * @module charts/config/builders/histogramOptions
 */

import { defaultTooltip } from '../defaultOptions'

/**
 * Crea opciones de ECharts para un gráfico histogram (evolutivo)
 * Esta es una versión simplificada - la clase Histogram tiene lógica más compleja
 * @param {Object} chart - Datos del chart
 * @param {string} chart.name - Nombre del chart
 * @param {string} chart.code - Código del chart
 * @param {string} chart.unit - Unidad de medida
 * @param {Array} chart.series - Series de datos
 * @param {Array} [chart.color] - Paleta de colores personalizada
 * @param {string} [group='sensors'] - Grupo del chart
 * @returns {Object} Configuración ECharts
 */
export function createHistogram(chart, group = 'sensors') {
  const colors = chart.color || ['#5470c6', '#91cc75', '#fac858', '#ee6666']

  // Preparar datos de series de manera simple
  const series = []
  const legendData = []

  if (chart.series && chart.series.length > 0) {
    chart.series.forEach((serie, index) => {
      legendData.push(serie.name || `Serie ${index + 1}`)

      // Procesar datos: extraer valores simples
      let data = serie.data || []
      if (data.length > 0 && Array.isArray(data[0].value)) {
        // Formato [timestamp, value] - extraer solo valores
        data = data.map(point => point.value[1])
      }

      series.push({
        name: serie.name || `Serie ${index + 1}`,
        type: serie.chart_type || 'line',
        data: data,
        connectNulls: true,
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        showSymbol: false,
        lineStyle: {
          width: 3,
          shadowColor: 'rgba(0, 0, 0, 0.1)',
          shadowBlur: 4,
          shadowOffsetX: 0,
          shadowOffsetY: 2
        },
        itemStyle: {
          color: serie.itemStyle?.color || colors[index % colors.length],
          borderWidth: 2,
          borderColor: '#ffffff',
          shadowColor: 'rgba(0, 0, 0, 0.1)',
          shadowBlur: 6,
          shadowOffsetX: 0,
          shadowOffsetY: 3
        },
        areaStyle: {
          opacity: 0.1,
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: serie.itemStyle?.color || colors[index % colors.length] },
              { offset: 1, color: 'rgba(255, 255, 255, 0.1)' }
            ]
          }
        }
      })
    })
  }

  const options = {
    title: {
      text: chart.name || 'Sensor Data',
      left: 'center',
      top: 10,
      textStyle: {
        fontSize: 18,
        fontWeight: '600',
        fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, sans-serif',
        color: '#1f2937'
      }
    },
    tooltip: {
      ...defaultTooltip,
      trigger: 'axis',
      confine: true,
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      textStyle: { 
        color: '#1f2937', 
        fontSize: '12px',
        fontFamily: 'Inter, sans-serif'
      },
      borderColor: '#e5e7eb',
      borderWidth: 1,
      borderRadius: 8,
      shadowColor: 'rgba(0, 0, 0, 0.1)',
      shadowBlur: 10,
      shadowOffsetX: 0,
      shadowOffsetY: 4,
      formatter: function(params) {
        let tooltip = `<div style="font-weight: 600; margin-bottom: 8px; color: #374151;">${chart.name || 'Sensor Data'}</div>`
        params.forEach(param => {
          const value = typeof param.value === 'number' ? param.value.toFixed(2) : param.value
          const unit = chart.unit ? ` ${chart.unit}` : ''
          tooltip += `<div style="margin: 4px 0; display: flex; align-items: center;">
            <span style="display: inline-block; width: 8px; height: 8px; border-radius: 50%; background-color: ${param.color}; margin-right: 8px;"></span>
            <span style="font-weight: 500;">${param.seriesName}:</span>
            <span style="margin-left: 4px; font-weight: 600;">${value}${unit}</span>
          </div>`
        })
        return tooltip
      }
    },
    legend: {
      data: legendData,
      bottom: 0,
      textStyle: { 
        fontSize: 12,
        fontFamily: 'Inter, sans-serif',
        color: '#6b7280'
      },
      itemStyle: {
        borderRadius: 4
      }
    },
    toolbox: {
      show: true,
      feature: {
        saveAsImage: { 
          show: true,
          title: 'Guardar imagen',
          iconStyle: {
            borderColor: '#6b7280'
          }
        },
        magicType: { 
          show: true, 
          type: ['line', 'bar'],
          title: {
            line: 'Línea',
            bar: 'Barra'
          },
          iconStyle: {
            borderColor: '#6b7280'
          }
        }
      },
      iconStyle: {
        borderColor: '#6b7280'
      }
    },
    grid: {
      left: 80,
      right: 40,
      bottom: 80,
      top: 80,
      borderColor: '#f3f4f6'
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      axisLabel: {
        show: true,
        fontSize: 12,
        rotate: 0,
        fontFamily: 'Inter, sans-serif',
        color: '#6b7280'
      },
      splitLine: { show: false },
      axisLine: {
        lineStyle: {
          color: '#e5e7eb'
        }
      }
    },
    yAxis: {
      name: chart.unit || '',
      type: 'value',
      axisLabel: {
        fontSize: 12,
        fontFamily: 'Inter, sans-serif',
        color: '#6b7280'
      },
      axisLine: {
        lineStyle: {
          color: '#e5e7eb'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#f9fafb',
          type: 'dashed'
        }
      }
    },
    series: series,
    animation: true,
    animationDuration: 500,
    animationEasing: 'cubic-bezier(0.4, 0, 0.2, 1)'
  }

  return options
}
