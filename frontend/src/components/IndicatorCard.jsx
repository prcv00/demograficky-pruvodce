import { formatNumber } from '../api'

const ROWS = [['municipality', 'Obec'], ['region', 'Kraj'], ['country', 'ČR']]

export default function IndicatorCard({ card }) {
  return (
    <article className="flex flex-col rounded-xl bg-surface p-4 shadow-sm">
      <h3 className="text-sm text-muted">{card.title}</h3>
      <div className="mt-1 text-3xl font-semibold tabular-nums">{formatNumber(card.value, { unit: card.unit })}</div>
      {card.detail && <p className="text-xs text-muted">{card.detail}</p>}

      {card.comparisons.map((c) => (
        <table key={c.label} className="mt-3 w-full text-sm">
          <caption className="text-left text-xs text-muted">{c.label}</caption>
          <tbody>
            {ROWS.map(([key, label]) => (
              <tr key={key} className={key === 'municipality' ? 'font-semibold' : 'text-muted'}>
                <td>{label}</td>
                <td className="text-right tabular-nums">{formatNumber(c[key], { unit: c.unit, signed: c.signed })}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ))}

      <p className="mt-3 text-sm text-ink-soft">{card.meaning}</p>
      {card.note && <p className="mt-2 text-xs text-muted">Pozn.: {card.note}</p>}
      <p className="mt-auto pt-3 text-xs text-faint">Zdroj: {card.source}</p>
    </article>
  )
}
