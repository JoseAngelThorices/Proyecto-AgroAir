// frontend/charts/config/cultivationConfig.js
import { defaultTooltip, gaugeDefaults, lineDefaults } from './defaultOptions.js';

// Colores específicos de cultivo
const cultivationGaugeColors = [
  [0.1, '#16A085'],
  [0.4, '#16A085'],
  [0.9, '#16A085'],
  [1, '#16A085']
];

// Función pura para gauge de cultivo
export function createCultivationGauge(data) {
  return {
    series: [{
      ...gaugeDefaults,
      axisLine: { lineStyle: { width: 30, color: cultivationGaugeColors } },
      title: { offsetCenter: [0, '70%'], fontSize: 15 },
      data: [{ value: data, name: 'Cobertura \nVegetal %' }]
    }]
  };
}

// Función pura para línea de cultivo
export function createCultivationLine(data, xData) {
  return {
    tooltip: defaultTooltip,
    xAxis: { type: 'category', data: xData },
    yAxis: { type: 'value' },
    series: [{
      ...lineDefaults,
      data
    }]
  };
}

// Wrappers
export class CultivoGauge {
  constructor(data) {
    this.options = createCultivationGauge(data);
  }
}

export class CultivoLine {
  constructor(data, xData) {
    this.options = createCultivationLine(data, xData);
  }
}