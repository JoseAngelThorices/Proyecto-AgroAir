/**
 * Clase Histogram - Factory de configuración ECharts para gráficos evolutivos (time series)
 * @module charts/config/classes/Histogram
 * 
 * Esta es la clase más compleja, incluye:
 * - Soporte para múltiples tipos de gráficos (line, bar)
 * - Modo comparación automático
 * - Colores alternados para humidity
 * - Tooltips personalizados con formato de fecha
 * - Exportación a Excel
 * - Configuración responsive (desktop/mobile)
 */

import dayjs from 'dayjs'
import settings from '../../../../globals'
import { createPalette } from '../../../../utils'
import {
    extractHumidityZones,
    getDateRange
} from '../../utils/chartHelpers'
import { generateAlternatingColors } from '../../utils/colorHelpers'

export class Histogram {
  constructor(chart, group = 'sensors', isDesktop = false) {
    this.title = chart.name
    this.code = chart.code
    this.unit = chart.unit
    this.format = chart.format
    this.dateFormat = chart.dateFormat
    this.group = group
    this.isDesktop = isDesktop
    this.chartData = chart // Guardar referencia para exportación
    this.min = []
    this.max = []
    this.min.push(chart.min)
    this.max.push(chart.max)
    this.maxColor = 'rgba(255,255,255,0.5)'
    this.minColor = 'rgba(255,255,255,0.5)'
    this.hiddenSeries = ['min', 'max']
    this.colors = (chart.color && typeof chart.color === 'string' ? createPalette(chart.color, chart.series.length) : settings.COLOR_PALETTE)
    
    // Usar 'time' para dateFormat 'time' independientemente del número de series
    const isTimeFormat = chart.dateFormat === 'time'
    this.type = isTimeFormat ? 'time' : 'category'
    this.maxInterval = 3600 * 15
    let counter = 0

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
        bottom: 10,
        data: [],
        selected: {},
        orient: 'horizontal',
        textStyle: {
          fontSize: 10,
          fontFamily: 'Inter, sans-serif',
          color: '#6b7280'
        },
        itemStyle: {
          borderRadius: 4
        },
        itemWidth: 20,
        itemHeight: 10,
        itemGap: 8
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
            },
            option: {
              bar: (function(chartLocal, instance){
                // Build a per-series template so magicType applies 'bar' to each original series
                const seriesTemplates = (chartLocal && chartLocal.series)
                  ? chartLocal.series.map(s => ({ name: s.name, type: 'bar', showSymbol: false }))
                  : [{ type: 'bar', showSymbol: false }]

                return {
                  xAxis: [
                    {
                      type: instance.type,
                      splitLine: {
                        show: false
                      },
                      axisLabel: {
                        formatter: value => instance.dateFormatter(value),
                        rotate: instance.isDesktop ? 90 : 0,
                        fontSize: instance.isDesktop ? 12 : 11,
                        fontFamily: 'Inter, sans-serif',
                        color: '#6b7280',
                        nameGap: 20,
                        hideOverlap: true,
                        showMinLabel: true,
                        showMaxLabel: true
                      },
                      axisTick: {
                        alignWithLabel: true,
                        show: true
                      },
                      axisLine: {
                        show: true,
                        lineStyle: {
                          color: '#e5e7eb'
                        }
                      },
                      boundaryGap: true,
                      splitNumber: undefined,
                      interval: 'auto',
                    }
                  ],
                  series: seriesTemplates.map(s => {
                    return {
                      name: s.name,
                      type: 'bar',
                      showSymbol: false,
                      barWidth: '80%',
                      barGap: '10%',
                      barCategoryGap: '5%',
                      barMaxWidth: null,
                      barMinHeight: 0,
                      itemStyle: {
                        borderRadius: [4, 4, 0, 0],
                        shadowColor: 'rgba(0, 0, 0, 0.1)',
                        shadowBlur: 4,
                        shadowOffsetX: 0,
                        shadowOffsetY: 2
                      }
                    }
                  })
                }
              })(chart, this)
            }
          },
          restore: { show: false, title: 'Update' }
        },
        iconStyle: {
          borderColor: '#6b7280'
        }
      },
      grid: {
        left: chart.code === 'volumen_hydroponic' ? '15%' : '12%',
        right: '8%',
        bottom: Math.max(70, Math.min(200, 50 + Math.ceil(chart.series.length / 3) * 25)),
        top: 40,
        containLabel: true,
        borderColor: '#f3f4f6'
      },
      xAxis: [
        {
          type: this.type,
          splitLine: {
            show: false
          },
          axisLabel: {
            formatter: (value) => {
              if (this.type === 'time') {
                let ms = value
                if (Number(value) < 1e12) ms = Number(value) * 1000
                const date = dayjs.utc(ms)
                if (!this.isDesktop) {
                  return date.format('DD/MM')
                }
                if (this.dateFormat === 'date') {
                  return date.format(settings.CHART_DATE_FORMAT)
                }
                return date.format('DD/MM HH:mm')
              }
              return this.dateFormatter(value)
            },
            rotate: 0,
            fontSize: this.isDesktop ? 11 : 11,
            fontFamily: 'Inter, sans-serif',
            color: '#6b7280',
            nameGap: 20,
            hideOverlap: true,
            showMinLabel: true,
            showMaxLabel: true
          },
          axisTick: {
            alignWithLabel: true
          },
          boundaryGap: this.type === 'time' ? false : true,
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
          nameTextStyle: {
            fontSize: 15,
            fontFamily: 'Inter, sans-serif',
            color: '#6b7280'
          },
          min: value => Math.floor(value.min * 0.95),
          max: value => Math.ceil(value.max * 1.05),
          scale: true,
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
        }
      ],
      series: [],
      animation: true,
      animationDuration: 500,
      animationEasing: 'cubic-bezier(0.4, 0, 0.2, 1)'
    }

    // Detectar modo comparación
    const chartType = chart.series[0]?.chart_type || 'line'
    const seriesOfSameType = chart.series.filter(s => (s.chart_type || 'line') === chartType)
    const isComparisonMode = seriesOfSameType.length > 1

    // Detectar modo comparativo para humidity y preparar colores específicos
    let humidityComparisonColors = null
    if (chart.code === 'humidity' && isComparisonMode) {
      const zonesMap = extractHumidityZones(chart.series)
      
      if (zonesMap.size === 2) {
        const zones = Array.from(zonesMap.entries())
        const baseColors = this.colors.slice(0, 2)
        
        humidityComparisonColors = new Map()
        zones.forEach(([zoneName, depths], zoneIndex) => {
          const baseColor = baseColors[zoneIndex]
          const { lightColor, darkColor } = generateAlternatingColors(baseColor)
          
          if (depths['10cm'] !== null) {
            humidityComparisonColors.set(depths['10cm'], lightColor)
          }
          if (depths['30cm'] !== null) {
            humidityComparisonColors.set(depths['30cm'], darkColor)
          }
        })
      }
    }

    chart.series.forEach((s, index) => {
      this.options.legend.data.push(s.name)
      
      // Para ciertos tipos de gráficos, solo la primera serie visible por defecto (solo en desktop)
      if (this.isDesktop) {
        const chartTypesWithSingleDefault = ['spraying-irrigation', 'irrigation', 'conductivity', 'drainage', 'humidity']
        const shouldShowOnlyFirst = chartTypesWithSingleDefault.includes(chart.code)
        const isFirstSeries = index === 0
        
        // Excepción para humidity con una sola zona
        let shouldShowAllForHumidity = false
        if (chart.code === 'humidity') {
          let hasZoneNames = false
          chart.series.forEach(serie => {
            const zoneMatch = serie.name.match(/(?:10\s*cm|30\s*cm)\s+(.+)/i)
            if (zoneMatch && zoneMatch[1].trim()) {
              hasZoneNames = true
            }
          })
          shouldShowAllForHumidity = !hasZoneNames
        }
        
        const shouldBeVisible = shouldShowAllForHumidity || !shouldShowOnlyFirst || isFirstSeries
        
        if (!shouldBeVisible) {
          this.options.legend.selected[s.name] = false
        }
      }

      // 🎨 Determinar color de la serie (usar colores personalizados para humidity en modo comparativo)
      let seriesColor = (humidityComparisonColors && humidityComparisonColors.has(index))
        ? humidityComparisonColors.get(index)
        : this.colors[counter % this.colors.length];

      // ⭐ FORZAR COLORES ESPECIALES SOLO PARA HUMIDITY CUANDO HAY DOS PROFUNDIDADES
      if (chart.code === "humidity" && chart.series.length === 2) {
        if (index === 1) {
          seriesColor = "#4CAF50";
        }
      }

      const serie = {
        name: s.name,
        showSymbol: false,  
        type: s.chart_type || 'line',
        data: s.data,
        smooth: false,
        symbol: 'circle',
        symbolSize: 4,

        // Color final aplicado
        color: seriesColor,

        connectNulls: false,

        lineStyle: {
          width: isComparisonMode ? 3 : 3,
          color: seriesColor,
          shadowColor: 'rgba(0,0,0,0)',
          shadowBlur: 0,
          shadowOffsetX: 0,
          shadowOffsetY: 0
        },

        itemStyle: {
          color: seriesColor,
          borderWidth: 0,
          shadowColor: 'rgba(0,0,0,0)',
          shadowBlur: 0
        },

        emphasis: {
          focus: 'series',
          lineStyle: {
            width: 5,
            color: seriesColor
          }
        },

        areaStyle: (s.chart_type || 'line') === 'line' && !isComparisonMode
          ? {
              opacity: 0.1,
              color: {
                type: 'linear',
                x: 0,
                y: 0,
                x2: 0,
                y2: 1,
                colorStops: [
                  { offset: 0, color: seriesColor },
                  { offset: 1, color: 'rgba(255,255,255,0.1)' }
                ]
              }
            }
          : undefined
      };


      // Add bar-specific configurations if it's a bar chart
      if ((s.chart_type || 'line') === 'bar') {
        if (isComparisonMode) {
          serie.barWidth = '40%'
          serie.barGap = '20%'
          serie.barCategoryGap = '40%'
          serie.itemStyle = {
            color: this.colors[counter % this.colors.length],
            borderRadius: [4, 4, 0, 0],
            shadowColor: 'rgba(0, 0, 0, 0.1)',
            shadowBlur: 4,
            shadowOffsetX: 0,
            shadowOffsetY: 2
          }
        } else {
          serie.barWidth = '80%'
          serie.barGap = '10%'
          serie.barCategoryGap = '5%'
          
          const skipColorAlternation = ['spraying-irrigation', 'volumen_hydroponic'].includes(chart.code)
          
          if (!skipColorAlternation) {
            const baseColor = this.colors[counter % this.colors.length]
            const { lightColor, darkColor } = generateAlternatingColors(baseColor)
            
            const dayCounts = {}
            s.data.forEach(point => {
              const timestamp = point.value[0]
              const day = dayjs(timestamp * 1000).utc().format('YYYY-MM-DD')
              dayCounts[day] = (dayCounts[day] || 0) + 1
            })
            const maxBarsPerDay = Math.max(...Object.values(dayCounts))
            const uniqueDays = [...new Set(s.data.map(point => dayjs(point.value[0] * 1000).utc().format('YYYY-MM-DD')))].sort()
            serie.data = s.data.map(point => {
              const timestamp = point.value[0]
              const day = dayjs(timestamp * 1000).utc().format('YYYY-MM-DD')
              const dayIndex = uniqueDays.indexOf(day)
              const isEven = dayIndex % 2 === 0
              return {
                value: point.value,
                itemStyle: {
                  color: isEven ? lightColor : darkColor
                }
              }
            })
          }
        }
      }

      this.options.series.push(serie)
      
      if (!humidityComparisonColors || !humidityComparisonColors.has(index)) {
        counter++
      }
    })

    const { fromDate, toDate } = getDateRange(chart)
    this.setThresholds(fromDate, toDate)
  }

  tooltipLine(marker, serieName, serieValue) {
    return (this.hiddenSeries.indexOf(serieName) > -1)
      ? ''
      : '<marker><serie-name>: <serie-value><br>'
        .replace('<marker>', marker)
        .replace('<serie-name>', serieName)
        .replace('<serie-value>', serieValue)
  }

  dateFormatter(value) {
    if (!value) return ''
    let ms = value
    if (Number(value) < 1e12) ms = Number(value) * 1000
    const date = dayjs.utc(ms)
    
    if (!this.isDesktop) {
      return date.format('DD/MM')
    }
    
    if (this.dateFormat === 'date') {
      return date.format(settings.CHART_DATE_FORMAT)
    }
    return date.format(settings.CHART_DATE_FORMAT) + ' ' + date.format(settings.CHART_TIME_FORMAT)
  }

  tooltipDateFormatter(value) {
    if (!value) return ''
    let ms = value
    if (Number(value) < 1e12) ms = Number(value) * 1000
    const date = dayjs.utc(ms)
    
    if (this.dateFormat === 'time') {
      return date.format('DD/MM') + ' ' + date.format(settings.CHART_TIME_FORMAT)
    }
    return date.format('DD/MM')
  }

  tooltipFormatter(series) {
    let tooltip = `<div style="font-weight: 600; margin-bottom: 8px; color: #374151;">${this.tooltipDateFormatter(series[0].axisValue)}</div>`
    series.forEach((serie) => {
      if (this.hiddenSeries.indexOf(serie.seriesName) === -1) {
        tooltip += `<div style="margin: 4px 0; display: flex; align-items: center;">
          <span style="display: inline-block; width: 8px; height: 8px; border-radius: 50%; background-color: ${serie.color}; margin-right: 8px;"></span>
          <span style="font-weight: 500;">${serie.seriesName}:</span>
          <span style="margin-left: 4px; font-weight: 600;">${serie.value[1]}</span>
        </div>`
      }
    })
    return tooltip
  }

  setThresholds(fromDate, toDate) {
    // Threshold lines (min/max) - simplified, not using filters since they're single values
    if (this.min.length === 1 && this.min[0] !== null && this.min[0] !== undefined) {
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
          formatter: ''
        },
        lineStyle: {
          opacity: 0.5,
          type: 'dashed',
          color: this.minColor
        }
      }
      this.options.series.push(min)
    }

    if (this.max.length === 1 && this.max[0] !== null && this.max[0] !== undefined) {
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
      this.options.series.push(max)
    }
  }

  updateSeries(series) {
    series.forEach((serie) => {
      const pageSerie = this.options.series.find(s => s.name === serie.name)
      if (pageSerie) {
        const num = serie.data.length
        pageSerie.data = pageSerie.data.concat(serie.data)
        pageSerie.data.splice(0, num)
      }
    })
  }
}
