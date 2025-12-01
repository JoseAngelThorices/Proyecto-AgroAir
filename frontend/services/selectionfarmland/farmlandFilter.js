export function filterFarmlands (list, query) {
  const q = String(query || '').trim().toLowerCase()
  if (!q) return Array.isArray(list) ? list : []
  return (Array.isArray(list) ? list : []).filter(e => {
    const name = String(e?.name || '').toLowerCase()
    const desc = String(e?.description || '').toLowerCase()
    const code = String(e?.code || '').toLowerCase()
    return name.includes(q) || desc.includes(q) || code.includes(q)
  })
}
