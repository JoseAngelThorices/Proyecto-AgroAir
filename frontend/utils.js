
export function formatString(template, params) {
  let auxTemplate = template;
  for (const prop in params) {
    auxTemplate = auxTemplate.replace(new RegExp('{\\s*' + prop + '\\s*}'), params[prop]);
  }
  return auxTemplate;
}

 
export function shadeColor(color, percent) {
  const f = parseInt(color.slice(1), 16);
  const t = percent < 0 ? 0 : 255;
  const p = percent < 0 ? percent * -1 : percent;

  const R = f >> 16;
  const G = (f >> 8) & 0x00FF;
  const B = f & 0x0000FF;

  return '#' + (
    0x1000000 + (Math.round((t - R) * p) + R)
    * 0x10000 + (Math.round((t - G) * p) + G)
    * 0x100 + (Math.round((t - B) * p) + B)
  ).toString(16).slice(1);
}

export function createPalette(color, datasetCount = null) {
  let colors;
  
  // Si tiene exactamente 2 datasets, usar contraste máximo (más oscuro y más claro)
  if (datasetCount === 2) {
    colors = [-0.75, 0.75, 0, -0.5, 0.50, -0.25, 0.25];
  } else {
    // Para 1 dataset o más de 2, usar el orden original (color original primero)
    colors = [0, -0.5, 0.50, -0.25, 0.25, -0.75, 0.75];
  }
  
  return colors.map(p => shadeColor(color, p));
}
