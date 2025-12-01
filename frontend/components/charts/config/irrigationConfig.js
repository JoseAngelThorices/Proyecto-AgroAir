// frontend/charts/config/irrigationConfig.js
import { axisDefaults, barDefaults, defaultTooltip, gridDefaults } from './defaultOptions.js';

// Constantes específicas de riego
const irrigationColors = {
  cultivo: '#27AE60',
  recomendado: '#3498DB',
  riego: '#1644a0',
  limite: '#8e12ae'
};

const irrigationEfficiencyStops = [
  { upTo: 15, color: '#E53935' },
  { upTo: 30, color: '#beca53' },
  { upTo: 50, color: '#57bd49' },
  { upTo: 100, color: '#427baaff' }
];

const irrigationLostWaterStops = [
  { upTo: 20, color: '#E53935' },
  { upTo: 40, color: '#fac858' },
  { upTo: 60, color: '#91cc75' },
  { upTo: 100, color: '#5470c6' }
];

// IRRIGATION_BAR_THEME (from original BaseLinearBar)
export const IRRIGATION_BAR_THEME = {
  // Estilo general
  height: 20,
  fontSize: 18,
  labelColor: '#000000ff',
  valueColor: '#263238',

  // Layout
  gridTop: 96,              // posición superior del grid (barra)
  titleGap: 70,             // ↑ más separación título ↔ rótulos
  sectorLabelOffset: 22,    // ↑ más separación rótulos ↔ barra
  labelFontSize: 16,

  // Posición horizontal de rótulos
  labelTexts: ['Seco', 'Óptimo', 'Exceso'],
  labelPercents: [0, 0.5, 1],

  // Valores de división para el mapeo del marcador (configurables)
  dividerValues: [60, 80],

  // Divisores visuales (líneas blancas en tercios)
  dividerPercents: [33.333, 66.666],
  dividerColor: '#FFFFFF',
  dividerWidth: 2,
  dividerOpacity: 0.95,

  // --- Marcador flotante ---
  marker: {
    type: 'triangle',          // 'triangle' | 'arrow'
    width: 14,                 // ancho base (px)
    height: 10,                // alto de la punta (px)
    gap: 1,                    // ↓ más cerca de la barra (antes 6)
    color: '#263238',          // color de relleno
    borderColor: '#FFFFFF',    // borde para contraste
    borderWidth: 1.2,
    shadowBlur: 2,
    shadowColor: 'rgba(0,0,0,0.25)'
  },

  // Gradientes por tramos
  efficiencyStops: irrigationEfficiencyStops,
  lostWaterStops: irrigationLostWaterStops
};

// Helper: {upTo,color} -> colorStops
function toGradientStops(stops) {
  var out = (stops || []).map(function (s) {
    return {
      offset: Math.min(1, Math.max(0, s.upTo / 100)),
      color: s.color
    };
  });
  if (!out.length) return [{ offset: 0, color: '#E0E0E0' }, { offset: 1, color: '#E0E0E0' }];
  if (out[0].offset > 0) out.unshift({ offset: 0, color: out[0].color });
  if (out[out.length - 1].offset < 1) out.push({ offset: 1, color: out[out.length - 1].color });
  return out;
}

// Helper: Map value to visual position based on ranges (inverted scale 100-0)
function mapValueToVisual(value, ranges) {
  const [a, b] = ranges || [60, 80];

  // Zona 1 (Seco): 100-80% -> posiciones visuales 0-33.33%
  if (value >= b) {
    const relativePos = (100 - value) / (100 - b); // 0 cuando value=100, 1 cuando value=80
    return relativePos * (100/3); // mapea a 0-33.33%
  }

  // Zona 2 (Óptimo): 80-60% -> posiciones visuales 33.33-66.66%
  if (value >= a) {
    const relativePos = (b - value) / (b - a); // 0 cuando value=80, 1 cuando value=60
    return (100/3) + relativePos * (100/3); // mapea a 33.33-66.66%
  }

  // Zona 3 (Exceso): 60-0% -> posiciones visuales 66.66-100%
  const relativePos = (a - value) / a; // 0 cuando value=60, 1 cuando value=0
  return (200/3) + relativePos * (100/3); // mapea a 66.66-100%
}

// ===== BaseLinearBar =====
export class BaseLinearBar {
  /**
   * @param {number} value 0..100
   * @param {string} label título
   * @param {Array<{upTo:number,color:string}>} stops gradiente
   * @param {object} theme base theme
   * @param {object} overrides permite sobreescribir (ej. {labelPercents:[0.05,0.53,0.98], marker:{type:'arrow'}})
   */
  constructor(value, label, stops, theme = IRRIGATION_BAR_THEME, overrides = {}) {
    // Object.assign en vez de spread por compatibilidad
    const T = Object.assign({}, theme, overrides);
    if (overrides && overrides.marker) {
      T.marker = Object.assign({}, theme.marker || {}, overrides.marker);
    }

    const clamp = v => Math.max(0, Math.min(100, +v || 0));
    const percent = clamp(value);
    const visualPercent = mapValueToVisual(percent, T.dividerValues || [60, 80]);
    const colorStops = toGradientStops(stops);

    // Layout fijo entre gauges (misma separación en todos)
    const gridLeft  = 16;
    const gridRight = 16;
    const gridTop   = T.gridTop;
    const pillH     = Math.max(10, T.height);

    this.options = {
      animation: true,
      animationDuration: 300,
      animationDurationUpdate: 300,

      // El título se coloca relativo al grid; si parte en 2 líneas,
      // la distancia barra↔rótulos sigue siendo igual.
      title: {
        text: label,
        left: 'center',
        top: Math.max(0, gridTop - T.sectorLabelOffset - T.titleGap),
        textStyle: { color: T.labelColor, fontSize: T.fontSize, fontWeight: 'bold' }
      },

      grid: { left: gridLeft, right: gridRight, top: gridTop, bottom: 50, containLabel: false },
      xAxis: { type: 'value', min: 0, max: 100, show: false },
      yAxis: { type: 'value', min: 0, max: 1, show: false },

      series: [
        // 1) Barra completa con gradiente
        {
          type: 'custom',
          silent: true,
          data: [0],
          renderItem: (params, api) => {
            const x0 = api.coord([0, 0])[0];
            const x1 = api.coord([100, 0])[0];
            const y  = api.coord([0, 0])[1] - pillH / 2;
            return {
              type: 'rect',
              shape: { x: x0, y, width: x1 - x0, height: pillH, r: pillH / 2 },
              style: { fill: { type: 'linear', x: 0, y: 0, x2: 1, y2: 0, colorStops } },
              z: 2
            };
          }
        },

        // 2) Divisores visuales
        {
          type: 'custom',
          silent: true,
          data: T.dividerPercents || [33.333, 66.666],
          renderItem: (params, api) => {
            const Tm = T;
            const xv = Math.max(0, Math.min(100, api.value(0)));
            const x  = api.coord([xv, 0])[0] - (Tm.dividerWidth / 2);
            const y  = api.coord([0, 0])[1] - (pillH / 2);
            return {
              type: 'rect',
              shape: { x, y, width: Tm.dividerWidth, height: pillH, r: pillH / 2 },
              style: { fill: Tm.dividerColor, opacity: Tm.dividerOpacity },
              z: 3
            };
          }
        },

        // 3) Marcador del valor (triángulo o flecha, flotando sobre la barra)
        {
          type: 'custom',
          data: [visualPercent],
          renderItem: (params, api) => {
            const xv = Math.max(0, Math.min(100, api.value(0)));
            const cx = api.coord([xv, 0])[0];                 // centro horizontal del marcador
            const yBarTop = api.coord([0, 0])[1] - pillH / 2; // borde superior de la píldora
            const M = T.marker || {};
            const w = Math.max(6, +M.width  || 12);
            const h = Math.max(6, +M.height || 10);
            const gap = Math.max(0, +M.gap || 6);
            const tipY = yBarTop - gap;          // punta del marcador (apunta a la barra)

            // --- Triángulo invertido (punta hacia abajo) ---
            if ((M.type || 'triangle') === 'triangle') {
              const points = [
                [cx, tipY],            // punta
                [cx - w / 2, tipY - h],
                [cx + w / 2, tipY - h]
              ];
              return {
                type: 'polygon',
                shape: { points },
                style: {
                  fill: M.color || T.valueColor,
                  stroke: M.borderColor || '#fff',
                  lineWidth: M.borderWidth != null ? M.borderWidth : 1,
                  shadowBlur: M.shadowBlur || 0,
                  shadowColor: M.shadowColor || 'transparent'
                },
                z: 20 // ← debajo de los rótulos (que van en z:30)
              };
            }

            // --- Flecha (asta + punta), centrada en cx, punta apuntando a la barra ---
            const shaftH = Math.round(h * 0.9);
            const shaftW = Math.max(2, Math.round(w * 0.28));
            const shaftTopY = tipY - h - shaftH;

            const triangle = {
              type: 'polygon',
              shape: {
                points: [
                  [cx, tipY],
                  [cx - w / 2, tipY - h],
                  [cx + w / 2, tipY - h]
                ]
              },
              style: {
                fill: M.color || T.valueColor,
                stroke: M.borderColor || '#fff',
                lineWidth: M.borderWidth != null ? M.borderWidth : 1
              }
            };

            const shaft = {
              type: 'rect',
              shape: {
                x: cx - shaftW / 2,
                y: shaftTopY,
                width: shaftW,
                height: shaftH,
                r: Math.min(2, shaftW / 2)
              },
              style: {
                fill: M.color || T.valueColor,
                stroke: M.borderColor || '#fff',
                lineWidth: M.borderWidth != null ? M.borderWidth : 1
              }
            };

            return {
              type: 'group',
              children: [shaft, triangle],
              z: 20 // ← debajo de los rótulos (z:30)
            };
          }
        },

        // 4) Rótulos por porcentaje anclados al grid (encima del marcador)
        {
          type: 'custom',
          silent: true,
          data: [0],
          renderItem: (params, api) => {
            const x0 = api.coord([0, 0])[0];
            const x1 = api.coord([100, 0])[0];
            const y  = api.coord([0, 0])[1] - (pillH / 2) - T.sectorLabelOffset;

            const texts  = T.labelTexts || ['Húmedo','Eficiente','Seco'];
            const pos    = T.labelPercents || [0, 0.5, 1];
            const alignF = function (p) { return p <= 0 ? 'left' : (p >= 1 ? 'right' : 'center'); };
            const children = texts.map(function (text, i) {
              const p = Math.max(0, Math.min(1, pos[i] != null ? pos[i] : 0));
              const x = x0 + p * (x1 - x0);
              return {
                type: 'text',
                style: {
                  x: x,
                  y: y,
                  text: text,
                  align: alignF(p),
                  verticalAlign: 'bottom',
                  fontSize: T.labelFontSize,
                  fill: T.labelColor
                }
              };
            });

            return { type: 'group', children: children };
          },
          z: 30 // ← por encima del marcador
        }
      ],

      tooltip: { show: false }
    };
  }
}

// ===== Wrappers =====
export class RiegoGauge extends BaseLinearBar {
  constructor(v, overrides = {}) {
    const title = `Eficiencia Parcela (${Math.round(v)}%)`;
    super(v, title, IRRIGATION_BAR_THEME.efficiencyStops, IRRIGATION_BAR_THEME, overrides);
  }
}

export class Riego2Gauge extends BaseLinearBar {
  constructor(value) {
    super(value, 'Agua Perdida', IRRIGATION_BAR_THEME.lostWaterStops, IRRIGATION_BAR_THEME);
  }
}

export class Riego3Gauge extends BaseLinearBar {
  constructor(value) {
    super(value, 'Variación Caudal', IRRIGATION_BAR_THEME.efficiencyStops, IRRIGATION_BAR_THEME);
  }
}

export class Riego4Gauge extends BaseLinearBar {
  constructor(value, overrides = {}) {
    const pct = Math.max(0, Math.min(100, +value || 0));
    const title = `Eficiencia Recomendada (${Math.round(pct)}%)`;
    super(pct, title, IRRIGATION_BAR_THEME.efficiencyStops, IRRIGATION_BAR_THEME, overrides);
  }
}

export class RiegoGaugeHidro extends BaseLinearBar {
  constructor(value) {
    const title = `Porcentaje de drenaje (${100 - Math.round(value)}%)`;
    super(value, title, IRRIGATION_BAR_THEME.efficiencyStops, IRRIGATION_BAR_THEME);
  }
}

export class Riego4GaugeHidro extends BaseLinearBar {
  constructor(value) {
    const title = `Drenaje Recomendado (${100 - Math.round(value)}%)`;
    super(value, title, IRRIGATION_BAR_THEME.efficiencyStops, IRRIGATION_BAR_THEME);
  }
}

// ===== Bar Charts =====
export function createIrrigationBar(dataA, dataB, dataC, dataD = null, title = 'Cultivo, Recomendado, Riego\n(m3/ha)') {
  const series = [];

    // Primero LÍMITE MENSUAL (solo si existe)
    if (dataD !== null) {
      series.push({
        name: 'Límite mensual',
        data: [0, 0, 0, dataD],
        itemStyle: { color: irrigationColors.limite }
      });
    }

    // Luego el resto en el orden correcto
    series.push(
      {
        name: 'Riego aplicado',
        data: [0, 0, dataC, dataD ? 0 : undefined].filter(v => v !== undefined),
        itemStyle: { color: irrigationColors.riego }
      },
      {
        name: 'Riego recomendado',
        data: [0, dataB, 0, dataD ? 0 : undefined].filter(v => v !== undefined),
        itemStyle: { color: irrigationColors.recomendado }
      },
      {
        name: 'Consumo de agua',
        data: [dataA, 0, 0, dataD ? 0 : undefined].filter(v => v !== undefined),
        itemStyle: { color: irrigationColors.cultivo }
      }
    );

   return {
    title: { text: title, left: '0%', right: '0%' },

    tooltip: {
      trigger: 'item',      // ← Tooltip individual
      backgroundColor: 'rgba(255,255,255,0.95)',
      borderColor: '#ddd',
      borderWidth: 1,
      textStyle: { color: '#333', fontSize: 13 },
      formatter: function (params) {
        return `
          <div style="padding:6px 10px;">
            <span style="
              display:inline-block;
              width:10px;
              height:10px;
              border-radius:50%;
              margin-right:6px;
              background:${params.color};
            "></span>
            <strong>${params.seriesName}:</strong> ${params.value}
          </div>
        `;
      }
    },

    legend: { top: dataD ? '12%' : '15%' },
    grid: { ...gridDefaults, top: dataD ? '24%' : '26%' },
    xAxis: axisDefaults.xAxis,
    yAxis: axisDefaults.yAxis,
    series: series.map(s => ({ ...barDefaults, stack: 'total', ...s }))
  };
}

export class RiegoBar {
  constructor(dataA, dataB, dataC) {
    this.options = createIrrigationBar(dataA, dataB, dataC);
  }
}

export class RiegoBar2 {
  constructor(dataA, dataB, dataC, dataD) {
    this.options = createIrrigationBar(dataA, dataB, dataC, dataD);
  }
}

export class RiegoBar3 {
  constructor(dataA, dataB, dataC) {
    this.options = createIrrigationBar(dataA, dataB, dataC, null, 'Barra 3');
  }
}