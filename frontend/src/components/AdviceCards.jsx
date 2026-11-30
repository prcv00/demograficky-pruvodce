const SEVERITY = {
  critical: { label: 'Kritické', icon: '⛔', border: 'border-critical' },
  warning: { label: 'Upozornění', icon: '⚠️', border: 'border-warning' },
  info: { label: 'Informace', icon: 'ℹ️', border: 'border-stone-400' },
}

export default function AdviceCards({ advice }) {
  if (!advice.length) return <p className="text-stone-500">Žádná doporučení – demografický vývoj obce je vyrovnaný.</p>

  return (
    <div className="space-y-3">
      {advice.map((item) => {
        const severity = SEVERITY[item.severity]
        return (
          <article key={item.id} className={`rounded-xl border-l-4 bg-white p-4 shadow-sm ${severity.border}`}>
            <div className="text-xs font-medium uppercase tracking-wide text-stone-500">
              {severity.icon} {severity.label}
            </div>
            <h3 className="mt-1 font-semibold">{item.title}</h3>
            <p className="mt-1 text-sm text-stone-700">{item.text}</p>
          </article>
        )
      })}
    </div>
  )
}
