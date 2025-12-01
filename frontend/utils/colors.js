/**
 * Color utility functions
 */

/**
 * Shade a color by a percentage
 * @param {string} color - Hex color string (e.g., '#2563eb')
 * @param {number} percent - Percentage to shade (-1 to 1, negative for darker, positive for lighter)
 * @returns {string} Shaded hex color
 */
export function shadeColor(color, percent) {
  const num = parseInt(color.replace("#", ""), 16)
  const amt = Math.round(2.55 * percent)
  const R = (num >> 16) + amt
  const G = (num >> 8 & 0x00FF) + amt
  const B = (num & 0x0000FF) + amt
  return "#" + (0x1000000 +
    (R < 255 ? R < 1 ? 0 : R : 255) * 0x10000 +
    (G < 255 ? G < 1 ? 0 : G : 255) * 0x100 +
    (B < 255 ? B < 1 ? 0 : B : 255)
  ).toString(16).slice(1)
}

/**
 * Create a color palette by shading a base color
 * @param {string} color - Base hex color
 * @param {number[]} shades - Array of shade percentages
 * @returns {string[]} Array of shaded colors
 */
export function createPalette(color, shades = [0, -0.5, 0.5]) {
  return shades.map(shade => shadeColor(color, shade))
}