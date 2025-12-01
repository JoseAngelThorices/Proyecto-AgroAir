const HOST = (import.meta.env.VITE_VUE_APP_FILES_BASE || 'https://agroairplatform.es').replace(/\/+$/, '')
const DEFAULT_REMOTE = `${HOST}/static/images/default-farm.jpg`

export function isHttpAbsolute (u) {
  return /^https?:\/\//i.test(String(u || ''))
}

export function absoluteImageUrl (photoPath) {
  if (!photoPath) return null
  if (isHttpAbsolute(photoPath)) return String(photoPath)
  const path = String(photoPath).charAt(0) === '/' ? String(photoPath) : `/${String(photoPath)}`
  return `${HOST}${path}`
}

export function getDefaultPic () {
  return DEFAULT_REMOTE
}

export function buildBackgroundStyle (farmlandPic) {
  const url = absoluteImageUrl(farmlandPic) || getDefaultPic()
  return { backgroundImage: `url("${url}")` }
}
