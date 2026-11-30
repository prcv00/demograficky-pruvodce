import { formatNumber } from '../api'

export default function StatTiles({ indicators }) {
  const tiles = [
    { label: 'Počet obyvatel', value: formatNumber(indicators.totalPopulation) },
    { label: 'Děti 0–14 let', value: `${formatNumber(indicators.childrenShare)} %` },
    { label: 'Senioři 65+', value: `${formatNumber(indicators.seniorsShare)} %` },
    { label: 'Index stáří', value: indicators.agingIndex ?? '–', hint: 'seniorů na 100 dětí' },
  ]

  return (
    <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
      {tiles.map((tile) => (
        <div key={tile.label} className="rounded-xl bg-white p-4 shadow-sm">
          <div className="text-sm text-stone-500">{tile.label}</div>
          <div className="mt-1 text-3xl font-semibold tabular-nums">{tile.value}</div>
          {tile.hint && <div className="text-xs text-stone-500">{tile.hint}</div>}
        </div>
      ))}
    </div>
  )
}
