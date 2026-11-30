async function getJson(url) {
  const response = await fetch(url)
  if (!response.ok) throw new Error(`Chyba ${response.status}`)
  return response.json()
}

export const searchMunicipalities = (query) => getJson(`/api/municipalities?q=${encodeURIComponent(query)}`)
export const getMunicipality = (code) => getJson(`/api/municipality/${code}`)

export const formatNumber = (value) => value.toLocaleString('cs-CZ')
