async function getJson(url) {
  const response = await fetch(url)
  if (!response.ok) throw new Error(response.status === 404 ? 'Obec nebyla nalezena.' : `Chyba ${response.status}`)
  return response.json()
}

export const searchMunicipalities = (query) => getJson(`/api/municipalities?q=${encodeURIComponent(query)}`)
export const getMunicipality = (code) => getJson(`/api/municipality/${code}`)

export function formatNumber(value, { unit = '', signed = false } = {}) {
  if (value === null || value === undefined) return '–'
  if (typeof value === 'string') return value
  const text = value.toLocaleString('cs-CZ', { maximumFractionDigits: 1, signDisplay: signed ? 'exceptZero' : 'auto' })
  return unit ? `${text} ${unit}` : text
}
