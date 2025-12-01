// frontend/charts/config/soilConfig.js
import { defaultTooltip, gaugeDefaults, lineDefaults } from './defaultOptions.js';

// Función pura para gauge de suelo
export function createSoilGauge(colours, data) {
  return {
    series: [{
      ...gaugeDefaults,
      min: 6,
      max: 36,
      axisLine: { lineStyle: { width: 30, color: colours } },
      axisTick: { distance: -10, length: 8, lineStyle: { color: '#fff', width: 2 } },
      splitLine: { distance: -20, length: 30, lineStyle: { color: '#fff', width: 4 } },
      title: { offsetCenter: [0, '70%'], fontSize: 14 },
      data: [{ value: data, name: 'Humedad Base Actual \n%' }]
    }]
  };
}

// Función pura para línea de suelo (asumiendo estructura similar)
export function createSoilLine(data, xData) {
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
export class SueloGauge {
  constructor(colours, data) {
    this.options = createSoilGauge(colours, data);
  }
}

export class SueloLine {
  constructor(data, xData) {
    this.options = createSoilLine(data, xData);
  }
}