import { useEffect, useState } from 'react'
import { getMunicipality } from './api'
import Dashboard from './components/Dashboard'
import MunicipalitySearch from './components/MunicipalitySearch'
import SourcesPage from './components/SourcesPage'

// Kontrastní obce z rešerše pro prezentaci
const SHOWCASE = [
  { code: '583413', name: 'Moravany', note: 'Brno-venkov · rychlý růst' },
  { code: '538442', name: 'Líbeznice', note: 'Praha-východ · růst s plánováním' },
  { code: '555215', name: 'Jáchymov', note: 'Karlovarský kraj · úbytek obyvatel' },
]

const usePage = () => {
  const [hash, setHash] = useState(window.location.hash)
  useEffect(() => {
    const update = () => setHash(window.location.hash)
    window.addEventListener('hashchange', update)
    return () => window.removeEventListener('hashchange', update)
  }, [])
  return hash === '#zdroje' ? 'sources' : 'dashboard'
}

export default function App() {
  const page = usePage()
  const [municipality, setMunicipality] = useState(null)
  const [error, setError] = useState(null)

  const loadMunicipality = (code) => {
    setError(null)
    window.location.hash = ''
    getMunicipality(code).then(setMunicipality).catch((e) => setError(e.message))
  }

  return (
    <main className="mx-auto max-w-6xl space-y-6 px-4 py-8">
      <header className="space-y-4">
        <nav className="flex items-baseline justify-between gap-4">
          <a href="#" className="text-3xl font-bold">Demografický průvodce starosty</a>
          <a href={page === 'sources' ? '#' : '#zdroje'} className="text-sm text-accent underline">
            {page === 'sources' ? 'Zpět na průvodce' : 'Zdroje'}
          </a>
        </nav>
        {page === 'dashboard' && (
          <>
            <p className="max-w-2xl text-stone-600">
              Několik podstatných čísel o obyvatelích vaší obce, srovnání s krajem a s Českem a co z nich může plynout pro plánování.
            </p>
            <MunicipalitySearch onSelect={loadMunicipality} />
            <div className="flex flex-wrap gap-2 text-sm">
              <span className="self-center text-stone-500">Ukázkové obce:</span>
              {SHOWCASE.map((s) => (
                <button key={s.code} onClick={() => loadMunicipality(s.code)} className="rounded-full border border-stone-300 bg-white px-3 py-1 hover:bg-stone-100">
                  {s.name} <span className="text-stone-500">· {s.note}</span>
                </button>
              ))}
            </div>
            {error && <p className="text-red-700">{error}</p>}
          </>
        )}
      </header>

      {page === 'sources' ? <SourcesPage /> : municipality && <Dashboard municipality={municipality} />}
    </main>
  )
}
