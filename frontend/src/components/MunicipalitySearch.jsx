import { useEffect, useState } from 'react'
import { searchMunicipalities } from '../api'

export default function MunicipalitySearch({ onSelect }) {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])

  useEffect(() => {
    if (query.length < 2) return setResults([])
    const timer = setTimeout(() => searchMunicipalities(query).then(setResults).catch(() => setResults([])), 250)
    return () => clearTimeout(timer)
  }, [query])

  const select = (municipality) => {
    onSelect(municipality.code)
    setQuery('')
  }

  return (
    <div className="relative w-full max-w-md">
      <input
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Vyhledejte svou obec…"
        aria-label="Vyhledat obec"
        className="w-full rounded-lg border border-stone-300 bg-white px-4 py-2.5 shadow-sm focus:border-accent focus:outline-none"
      />
      {results.length > 0 && (
        <ul className="absolute z-10 mt-1 max-h-80 w-full overflow-auto rounded-lg border border-stone-200 bg-white shadow-lg">
          {results.map((m) => (
            <li key={m.code}>
              <button onClick={() => select(m)} className="w-full px-4 py-2 text-left hover:bg-stone-100">
                {m.name} <span className="text-sm text-stone-500">· okres {m.district}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
