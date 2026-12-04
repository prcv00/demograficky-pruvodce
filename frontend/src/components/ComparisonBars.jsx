import { Typography } from 'antd'
import { formatNumber } from '../api'
import { useColors } from '../theme'

const ROWS = [['municipality', 'Obec'], ['region', 'Kraj'], ['country', 'ČR']]

// Srovnání obec / kraj / ČR jako malé pruhy; se zápornými hodnotami pruhy vycházejí od středové osy
export default function ComparisonBars({ comparison: c, color }) {
  const { token } = useColors()
  const values = ROWS.map(([key]) => c[key]).filter((v) => v !== null && v !== undefined)
  const max = Math.max(...values.map(Math.abs), 0) || 1
  const diverging = values.some((v) => v < 0)

  return (
    <div style={{ marginTop: 12 }}>
      <Typography.Text type="secondary" style={{ fontSize: 12 }}>{c.label}</Typography.Text>
      {ROWS.map(([key, label]) => {
        const value = c[key]
        const isObec = key === 'municipality'
        const share = value === null || value === undefined ? 0 : (Math.abs(value) / max) * (diverging ? 50 : 100)
        const left = diverging ? (value < 0 ? 50 - share : 50) : 0
        return (
          <div key={key} style={{ display: 'grid', gridTemplateColumns: '40px 1fr 72px', alignItems: 'center', gap: 8, marginTop: 4 }}>
            <span style={{ fontSize: 13, fontWeight: isObec ? 600 : 400, color: isObec ? token.colorText : token.colorTextSecondary }}>{label}</span>
            <div style={{ position: 'relative', height: 10, borderRadius: 5, background: token.colorFillQuaternary }}>
              {diverging && <div style={{ position: 'absolute', left: '50%', top: -2, bottom: -2, width: 1, background: token.colorBorder }} />}
              <div style={{
                position: 'absolute', left: `${left}%`, width: `${share}%`, height: '100%', borderRadius: 5,
                background: isObec ? color : token.colorTextQuaternary,
              }} />
            </div>
            <span style={{ fontSize: 13, textAlign: 'right', fontVariantNumeric: 'tabular-nums', fontWeight: isObec ? 600 : 400, color: isObec ? token.colorText : token.colorTextSecondary }}>
              {formatNumber(value, { unit: c.unit, signed: c.signed })}
            </span>
          </div>
        )
      })}
    </div>
  )
}
