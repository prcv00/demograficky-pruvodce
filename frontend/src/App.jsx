import { useState } from 'react'
import { getMunicipality } from './api'
import AdviceCards from './components/AdviceCards'
import AgePyramid from './components/AgePyramid'
import MunicipalitySearch from './components/MunicipalitySearch'
import StatTiles from './components/StatTiles'

export default function App() {
  const [municipality, setMunicipality] = useState(null)
  const [error, setError] = useState(null)

  const loadMunicipality = (code) => {
    setError(null)
    getMunicipality(code).then(setMunicipality).catch((e) => setError(e.message))
  }

  return (
    <main className="mx-auto max-w-6xl space-y-6 px-4 py-8">
      <header className="space-y-4">
        <h1 className="text-3xl font-bold">Demografický průvodce starosty</h1>
        <MunicipalitySearch onSelect={loadMunicipality} />
        {error && <p className="text-critical">{error}</p>}
      </header>

      {municipality && (
        <>
          <h2 className="text-2xl font-semibold">
            {municipality.name}{' '}
            <span className="text-base font-normal text-stone-500">· stav k roku {municipality.indicators.year}</span>
          </h2>
          <StatTiles indicators={municipality.indicators} />
          <div className="grid gap-6 lg:grid-cols-5">
            <section className="rounded-xl bg-white p-4 shadow-sm lg:col-span-3">
              <h3 className="mb-2 font-semibold">Věková pyramida</h3>
              <AgePyramid pyramid={municipality.pyramid} />
            </section>
            <section className="lg:col-span-2">
              <h3 className="mb-2 font-semibold">Doporučení pro starostu</h3>
              <AdviceCards advice={municipality.advice} />
            </section>
          </div>
        </>
      )}
    </main>
  )
}
