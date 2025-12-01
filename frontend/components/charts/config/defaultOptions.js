// frontend/charts/config/defaultOptions.js
export const defaultColors = {
  primary: '#5470c6',
  secondary: '#91cc75',
  warning: '#fac858',
  danger: '#ee6666',
  success: '#27AE60',
  info: '#3498DB',
  dark: '#1644a0'
};

export const defaultTooltip = {
  trigger: 'axis',
  confine: true,
  axisPointer: { type: 'shadow' }
};

export const gaugeDefaults = {
  type: 'gauge',
  axisLine: { lineStyle: { width: 30 } },
  pointer: { itemStyle: { color: 'auto' } },
  axisTick: { distance: -30, length: 8, lineStyle: { color: '#fff', width: 2 } },
  splitLine: { distance: -30, length: 30, lineStyle: { color: '#fff', width: 4 } },
  axisLabel: { color: 'auto', distance: -60, fontSize: 20 },
  title: { offsetCenter: [0, '70%'], fontSize: 18 },
  detail: { valueAnimation: true, formatter: '{value} ', color: 'auto' }
};

export const barDefaults = {
  type: 'bar',
  barWidth: '60%',
  label: { show: true, fontSize: 20, color: '#fff', formatter: param => param.data === 0 ? '' : param.data }
};

export const lineDefaults = {
  type: 'line',
  smooth: true
};

export const gridDefaults = { top: '26%', left: '2%', right: '6%', bottom: '20%', containLabel: true };

export const axisDefaults = {
  xAxis: { type: 'value', axisLine: { show: true, lineStyle: { color: '#333' } }, splitLine: { show: true, lineStyle: { color: '#e0e0e0', type: 'solid' } } },
  yAxis: { type: 'category', axisLabel: { show: false } }
};