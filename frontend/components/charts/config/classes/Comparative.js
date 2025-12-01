/**
 * Clase Comparative - Factory de configuración ECharts para gráficos comparativos
 * @module charts/config/classes/Comparative
 */

import dayjs from 'dayjs'
import settings from '../../../../globals'
import { createPalette } from '../../../../utils'
import { getDateRange, removeDuplicates } from '../../utils/chartHelpers'

/**
 * Crea una instancia de configuración para gráfico comparativo
 * Incluye funcionalidad de thresholds, tooltips personalizados y exportación a Excel
 */
export class Comparative {
  constructor(chart, group = 'group') {
    this.title = chart.name
    this.code = chart.code
    this.unit = chart.unit
    this.format = chart.format
    this.group = group
    this.chartData = chart // Guardar referencia para exportación
    this.min = []
    this.max = []
    this.maxColor = '#ff5064'
    this.minColor = '#ff5064'
    this.hiddenSeries = ['min', 'max']
    this.colors = (chart.color ? createPalette(chart.color, chart.series.length) : settings.COLOR_PALETTE)

    this.options = {
      tooltip: {
        trigger: 'axis',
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
        formatter: series => this.tooltipFormatter(series)
      },
      color: this.colors,
      legend: {
        bottom: 25,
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
        padding: [5, 5, 5, 5],
        feature: {
          mark: { show: true },
          saveAsImage: { 
            show: true, 
            title: 'Guardar imagen',
            iconStyle: {
              borderColor: '#6b7280'
            }
          },
          myExportExcel: {
            show: true,
            title: 'Exportar a Excel',
            icon: 'path://M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6zm4 18H6V4h7v5h5v11zM8 11h8v2H8v-2zm0 4h8v2H8v-2z',
            onclick: () => {
              const event = new CustomEvent('chart-export-excel', { 
                detail: { 
                  chartData: this.chartData,
                  chartTitle: this.title,
                  chartCode: this.code
                } 
              })
              window.dispatchEvent(event)
            },
            iconStyle: {
              borderColor: '#6b7280'
            }
          },
          dataView: { show: false, readOnly: false, title: 'Data View' },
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
          },
          restore: { show: false, title: 'Update' }
        },
        iconStyle: {
          borderColor: '#6b7280'
        }
      },
      grid: {
        left: 20,
        right: 30,
        bottom: 70,
        top: 50,
        containLabel: true,
        borderColor: '#f3f4f6'
      },
      xAxis: [
        {
          type: 'category',
          splitLine: {
            show: false
          },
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
        }
      ],
      yAxis: [
        {
          name: this.unit,
          type: 'value',
          axisLabel: {
            fontFamily: 'Inter, sans-serif',
            color: '#6b7280',
            fontSize: 11
          },
          min: 'dataMin',
          max: 'dataMax',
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
        }
      ],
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

    chart.series.forEach((s) => {
      this.options.legend.data.push(s.name)
      const serie = {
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
              { offset: 0, color: this.colors[this.options.series.length % this.colors.length] },
              { offset: 1, color: 'rgba(255, 255, 255, 0.1)' }
            ]
          }
        }
      }

      if (s.thresholds && s.thresholds.length === 2) {
        if (s.thresholds[0] !== null) {
          this.min.push(s.thresholds[0])
        }
        if (s.thresholds[1] !== null) {
          this.max.push(s.thresholds[1])
        }
      }

      this.options.series.push(serie)
    })

    const { fromDate, toDate } = getDateRange(chart)
    this.setThresholds(fromDate, toDate)
  }

  tooltipLine(marker, serieName, data) {
    const date = dayjs(data.name, 'X').format('LLL')
    return (this.hiddenSeries.indexOf(serieName) > -1)
      ? ''
      : '<marker><serie-name>: <serie-value><br>'
        .replace('<marker>', marker)
        .replace('<serie-name>', date)
        .replace('<serie-value>', data.value[1])
  }

  tooltipFormatter(series) {
    let tooltip = `<div style="font-weight: 600; margin-bottom: 8px; color: #374151;">${this.title}</div>`
    series.forEach((serie) => {
      if (this.hiddenSeries.indexOf(serie.seriesName) === -1) {
        const date = dayjs(serie.data.name, 'X').format('LLL')
        const value = serie.data.value[1]
        tooltip += `<div style="margin: 4px 0; display: flex; align-items: center;">
          <span style="display: inline-block; width: 8px; height: 8px; border-radius: 50%; background-color: ${serie.color}; margin-right: 8px;"></span>
          <span style="font-weight: 500;">${date}:</span>
          <span style="margin-left: 4px; font-weight: 600;">${value}</span>
        </div>`
      }
    })
    return tooltip
  }

  getMinValue(series) {
    return series.reduce(
      (min, e) => ((e.value[1] !== null) && (e.value[1] < min) ? e.value[1] : min),
      Number.MAX_SAFE_INTEGER
    )
  }

  getMaxValue(series) {
    return series.reduce(
      (max, e) => ((e.value[1] !== null) && (e.value[1] > max) ? e.value[1] : max),
      Number.MIN_SAFE_INTEGER
    )
  }

  setThresholds(fromDate, toDate) {
    // Remove duplicated values using utility
    this.min = removeDuplicates(this.min)
    this.max = removeDuplicates(this.max)

    // If only one value left, set line.
    if (this.min.length === 1) {
      const min = {
        name: 'min',
        yAxisIndex: 0,
        type: 'line',
        data: [[fromDate, this.min[0]], [toDate, this.min[0]]],
        symbol: 'circle',
        color: this.minColor,
        label: {
          show: true,
          position: [3, -15],
          formatter: 'min: ' + this.min[0]
        },
        lineStyle: {
          opacity: 0.5,
          type: 'dashed',
          color: this.minColor
        }
      }
      this.options.series.push(min)
    }

    if (this.max.length === 1) {
      const max = {
        name: 'max',
        yAxisIndex: 0,
        type: 'line',
        data: [[fromDate, this.max[0]], [toDate, this.max[0]]],
        symbol: 'circle',
        color: this.maxColor,
        label: {
          show: true,
          position: [3, -15],
          formatter: 'max: ' + this.max[0]
        },
        lineStyle: {
          opacity: 0.5,
          type: 'dashed',
          color: this.maxColor
        }
      }

      if (this.min.length === 1) {
        max.markArea = {
          silent: true,
          itemStyle: {
            color: '#faa',
            opacity: 0.1
          },
          data: [[
            {
              name: 'Mark area covers all data',
              coord: [fromDate, this.min[0]]
            },
            {
              coord: [toDate, this.max[0]]
            }
          ]]
        }
      }
      this.options.series.push(max)
    }
  }
}
