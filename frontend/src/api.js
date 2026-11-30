// Data jsou předpočítaná do JSON souborů (backend/export_static.py), web proto běží i staticky na GitHub Pages.
const DATA_URL = `${import.meta.env.BASE_URL}data/`

async function getJson(url) {
  const response = await fetch(url)
  if (!response.ok) throw new Error(response.status === 404 ? 'Obec nebyla nalezena.' : `Chyba ${response.status}`)
  return response.json()
}

// Bez diakritiky a velikosti písmen, stejně jako klíč `key` z exportu: 'Jáchymov' -> 'jachymov'
const searchKey = (text) => text.normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase()

let municipalitiesPromise
export async function searchMunicipalities(query) {
  municipalitiesPromise ??= getJson(`${DATA_URL}municipalities.json`)
  const key = searchKey(query)
  return (await municipalitiesPromise).filter((m) => m.key.includes(key)).slice(0, 20)
}

export const getMunicipality = (code) => getJson(`${DATA_URL}obec/${code}.json`)

export function formatNumber(value, { unit = '', signed = false } = {}) {
  if (value === null || value === undefined) return '–'
  if (typeof value === 'string') return value
  const text = value
    .toLocaleString('cs-CZ', { maximumFractionDigits: 1, signDisplay: signed ? 'exceptZero' : 'auto' })
    .replace('-', '\u2212') // jednotně typografický znak minus (−), stejně jako backend (czech.num)
  return unit ? `${text} ${unit}` : text
}
