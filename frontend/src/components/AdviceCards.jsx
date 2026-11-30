const KIND = {
  advice: { label: 'Doporučení', icon: '💡', border: 'border-accent' },
  caution: { label: 'Upozornění', icon: '⚠️', border: 'border-warning' },
}

export default function AdviceCards({ advice }) {
  if (!advice.length) return <p className="text-stone-500">Pro tuto obec nemáme žádné doporučení – vývoj odpovídá kraji.</p>

  return (
    <div className="grid gap-3 md:grid-cols-2">
      {advice.map((item) => {
        const kind = KIND[item.kind]
        return (
          <article key={item.id} className={`rounded-xl border-l-4 bg-white p-4 shadow-sm ${kind.border}`}>
            <div className="text-xs font-medium uppercase tracking-wide text-stone-500">{kind.icon} {kind.label}</div>
            <h3 className="mt-1 font-semibold">{item.title}</h3>
            <p className="mt-1 text-sm text-stone-600">{item.reason}</p>
            <p className="mt-2 text-sm">
              {item.text}{' '}
              <a href="#zdroje" className="text-stone-500 underline hover:text-stone-800">({item.citation})</a>
            </p>
          </article>
        )
      })}
    </div>
  )
}
