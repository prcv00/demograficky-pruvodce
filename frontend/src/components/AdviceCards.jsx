const KIND = {
  advice: { label: 'Doporučení', icon: '💡', border: 'border-accent' },
  caution: { label: 'Upozornění', icon: '⚠️', border: 'border-warning' },
  hint: { label: 'Orientačně', icon: '🔎', border: 'border-line' },
  info: { label: 'Pro informaci', icon: 'ℹ️', border: 'border-line' },
}

export default function AdviceCards({ advice }) {
  if (!advice.length) return <p className="text-muted">Pro tuto obec nemáme žádné doporučení – vývoj odpovídá kraji.</p>

  return (
    <div className="grid gap-3 md:grid-cols-2">
      {advice.map((item) => {
        const kind = KIND[item.kind]
        return (
          <article key={item.id} className={`rounded-xl border-l-4 bg-surface p-4 shadow-sm ${kind.border}`}>
            <div className="text-xs font-medium uppercase tracking-wide text-muted">{kind.icon} {kind.label}</div>
            <h3 className="mt-1 font-semibold">{item.title}</h3>
            <p className="mt-1 text-sm text-muted">{item.reason}</p>
            {item.text && (
              <p className="mt-2 text-sm">
                {item.text}{' '}
                {item.citation && <a href="#zdroje" className="text-muted underline hover:text-ink">({item.citation})</a>}
              </p>
            )}
          </article>
        )
      })}
    </div>
  )
}
