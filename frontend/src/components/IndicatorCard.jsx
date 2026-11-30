import { formatNumber } from '../api'

const ROWS = [['municipality', 'Obec'], ['region', 'Kraj'], ['country', 'ČR']]

export default function IndicatorCard({ card }) {
  return (
    <article className="flex flex-col rounded-xl bg-white p-4 shadow-sm">
      <h3 className="text-sm text-stone-500">{card.title}</h3>
      <div className="mt-1 text-3xl font-semibold tabular-nums">{formatNumber(card.value, { unit: card.unit })}</div>
      {card.detail && <p className="text-xs text-stone-500">{card.detail}</p>}

      {card.comparisons.map((c) => (
        <table key={c.label} className="mt-3 w-full text-sm">
          <caption className="text-left text-xs text-stone-500">{c.label}</caption>
          <tbody>
            {ROWS.map(([key, label]) => (
              <tr key={key} className={key === 'municipality' ? 'font-semibold' : 'text-stone-600'}>
                <td>{label}</td>
                <td className="text-right tabular-nums">{formatNumber(c[key], { unit: c.unit, signed: c.signed })}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ))}

      <p className="mt-3 text-sm text-stone-700">{card.meaning}</p>
      <p className="mt-auto pt-3 text-xs text-stone-400">Zdroj: {card.source}</p>
    </article>
  )
}
