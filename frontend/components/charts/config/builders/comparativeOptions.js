/**
 * Builder para opciones de gráficos comparativos
 * Función pura que retorna configuración ECharts
 * @module charts/config/builders/comparativeOptions
 */

import { defaultTooltip } from '../defaultOptions'

/**
 * Crea opciones de ECharts para un gráfico comparativo
 * @param {Object} chart - Datos del chart
 * @param {string} chart.name - Nombre del chart
 * @param {string} chart.unit - Unidad de medida
 * @param {Array} chart.series - Series de datos
 * @param {Array} [chart.color] - Paleta de colores personalizada
 * @param {string} [group='group'] - Grupo del chart
 * @returns {Object} Configuración ECharts
 */
export function createComparative(chart, group = 'group') {
  const colors = chart.color || ['#5470c6', '#91cc75', '#fac858', '#ee6666']

  const options = {
    tooltip: {
      ...defaultTooltip,
      confine: true,
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      textStyle: { 
        color: '#1f2937', 
        fontSize: '12px',
        fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, sans-serif'
      },
      borderColor: '#e5e7eb',
      borderWidth: 1,
      borderRadius: 8,
      shadowColor: 'rgba(0, 0, 0, 0.1)',
      shadowBlur: 10,
      shadowOffsetX: 0,
      shadowOffsetY: 4,
      formatter: function(series) {
        let tooltip = `<div style="font-weight: 600; margin-bottom: 8px; color: #374151;">${chart.name}</div>`
        series.forEach(serie => {
          tooltip += `<div style="margin: 4px 0; display: flex; align-items: center;">
            <span style="display: inline-block; width: 8px; height: 8px; border-radius: 50%; background-color: ${serie.color}; margin-right: 8px;"></span>
            <span style="font-weight: 500;">${serie.seriesName}:</span>
            <span style="margin-left: 4px; font-weight: 600;">${serie.data.value[1]}</span>
          </div>`
        })
        return tooltip
      }
    },
    color: colors,
    legend: { 
      bottom: 0, 
      data: [], 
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
      left: 20, 
      right: 30, 
      bottom: 60, 
      top: 50, 
      containLabel: true,
      borderColor: '#f3f4f6'
    },
    xAxis: [{ 
      type: 'category', 
      splitLine: { show: false }, 
      axisLabel: { 
        show: false,
        fontFamily: 'Inter, sans-serif',
        color: '#6b7280'
      }, 
      boundaryGap: false,
      axisLine: {
        lineStyle: {
          color: '#e5e7eb'
        }
      }
    }],
    yAxis: [{ 
      name: chart.unit, 
      type: 'value', 
      min: 'dataMin', 
      max: 'dataMax',
      axisLabel: {
        fontFamily: 'Inter, sans-serif',
        color: '#6b7280',
        fontSize: 11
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
    }],
    series: [],
    dataZoom: { 
      bottom: 15, 
      show: true, 
      realtime: true, 
      start: 0, 
      end: 100,
      borderColor: '#e5e7eb',
      backgroundColor: '#f9fafb',
      handleStyle: {
        color: '#d1d5db',
        borderColor: '#9ca3af'
      },
      textStyle: {
        color: '#6b7280',
        fontFamily: 'Inter, sans-serif'
      }
    },
    animation: true,
    animationDuration: 500,
    animationEasing: 'cubic-bezier(0.4, 0, 0.2, 1)'
  }

  // Añadir series
  chart.series.forEach(s => {
    options.legend.data.push(s.name)
    options.series.push({
      name: s.name,
      connectNulls: true,
      type: s.chart_type || 'line',
      data: s.data,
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
            { offset: 0, color: s.color || colors[options.series.length % colors.length] },
            { offset: 1, color: 'rgba(255, 255, 255, 0.1)' }
          ]
        }
      }
    })
  })

  return options
}
