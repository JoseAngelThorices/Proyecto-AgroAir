// frontend/charts/config/nutrientConfig.js
import { barDefaults, defaultTooltip, gaugeDefaults, gridDefaults } from './defaultOptions.js';

// Constantes específicas de nutrientes
const nutrientGaugeColors = [
  [0.6, '#E74C3C'],
  [0.7, '#e78c3c'],
  [0.8, '#2ECC71'],
  [0.9, '#1644a0'],
  [1, '#F1C40F']
];

// Función pura para gauge de nutrientes
export function createNutrientGauge(data, name = 'Eficiencia \nNitrógeno') {
  return {
    series: [{
      ...gaugeDefaults,
      axisLine: { lineStyle: { width: 30, color: nutrientGaugeColors } },
      data: [{ value: data, name }]
    }]
  };
}

// Función pura para barra de nutrientes
export function createNutrientBar(dataA, dataB, title = 'Nitrógeno (kg/ha)') {
  return {
    title: { text: title, left: '25%', right: '25%' },
    tooltip: defaultTooltip,
    legend: { top: '8%' },
    grid: { ...gridDefaults, top: '20%' },
    xAxis: { type: 'value' },
    yAxis: { type: 'category' },
    series: [
      {
        name: 'N Perdido',
        ...barDefaults,
        stack: 'total',
        emphasis: { focus: 'series' },
        itemStyle: { color: '#E74C3C' },
        data: [dataA, 0]
      },
      {
        name: 'N Riego',
        ...barDefaults,
        stack: 'total',
        emphasis: { focus: 'series' },
        itemStyle: { color: '#1644a0' },
        data: [0, dataB]
      }
    ]
  };
}

// Wrappers
export class NutrientesGauge {
  constructor(data) {
    this.options = createNutrientGauge(data);
  }
}

export class NutrientesBar {
  constructor(dataA, dataB) {
    this.options = createNutrientBar(dataA, dataB);
  }
}

// Agregar wrappers para variantes
export class Nutrientes2Gauge {
  constructor(data) {
    this.options = createNutrientGauge(data, 'Otra Eficiencia');
  }
}

export class Nutrientes2Bar {
  constructor(dataA, dataB) {
    this.options = createNutrientBar(dataA, dataB, 'Otro Título');
  }
}