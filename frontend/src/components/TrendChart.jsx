import { Bar, BarChart, CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { formatNumber } from '../api'
import { chartProps, useColors } from '../theme'

// Vývoj posledních let jedné řady (bez předpovědí): type 'line' pro stavy, 'bar' pro roční počty;
// breakYear vyznačí zlom v řadě (např. přepočet podle sčítání)
export default function TrendChart({ data, dataKey, label, type, color, breakYear }) {
  const { token } = useColors()
  const { axisTick, gridStroke, tooltip } = chartProps(token)
  const Chart = type === 'bar' ? BarChart : LineChart
  return (
    <ResponsiveContainer width="100%" height={220}>
      <Chart data={data} margin={{ top: 16, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke={gridStroke} />
        <XAxis dataKey="year" tick={axisTick} />
        <YAxis tick={axisTick} tickFormatter={formatNumber} allowDecimals={false} width={56} domain={type === 'bar' ? [0, 'auto'] : ['auto', 'auto']} />
        <Tooltip formatter={(value) => [formatNumber(value), label]} {...tooltip} />
        {breakYear && (
          <ReferenceLine x={breakYear} stroke={token.colorTextSecondary} strokeDasharray="4 4"
            label={{ value: 'Sčítání 2021', position: 'insideTopLeft', fill: token.colorTextSecondary, fontSize: 11 }} />
        )}
        {type === 'bar'
          ? <Bar dataKey={dataKey} fill={color} isAnimationActive={false} />
          : <Line dataKey={dataKey} stroke={color} strokeWidth={2.5} dot={{ r: 4, fill: color }} isAnimationActive={false} />}
      </Chart>
    </ResponsiveContainer>
  )
}
