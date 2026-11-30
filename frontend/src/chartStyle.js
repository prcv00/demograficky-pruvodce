// Společný vzhled grafů (Recharts); barvy z index.css, takže fungují i v tmavém režimu
export const axisTick = { fill: 'var(--color-muted)', fontSize: 12 }
export const gridStroke = 'var(--color-line)'
export const tooltipProps = {
  cursor: { fill: 'var(--color-hover)' },
  contentStyle: { backgroundColor: 'var(--color-surface)', borderColor: 'var(--color-line)', borderRadius: 8 },
  labelStyle: { color: 'var(--color-ink)' },
}
