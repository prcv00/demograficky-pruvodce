import { Bar, BarChart, CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { formatNumber } from '../api'
import { axisTick, gridStroke, tooltipProps } from '../chartStyle'

// Vývoj posledních let jedné řady (bez předpovědí): type 'line' pro stavy, 'bar' pro roční počty;
// breakYear vyznačí zlom v řadě (např. přepočet podle sčítání)
export default function TrendChart({ data, dataKey, label, type, breakYear }) {
  const Chart = type === 'bar' ? BarChart : LineChart
  return (
    <ResponsiveContainer width="100%" height={200}>
      <Chart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid vertical={false} stroke={gridStroke} />
        <XAxis dataKey="year" tick={axisTick} />
        <YAxis tick={axisTick} tickFormatter={formatNumber} width={56} domain={type === 'bar' ? [0, 'auto'] : ['auto', 'auto']} />
        <Tooltip formatter={(value) => [formatNumber(value), label]} {...tooltipProps} />
        {breakYear && (
          <ReferenceLine x={breakYear} stroke="var(--color-muted)" strokeDasharray="4 4"
            label={{ value: 'Sčítání 2021', position: 'insideTopLeft', fill: 'var(--color-muted)', fontSize: 11 }} />
        )}
        {type === 'bar'
          ? <Bar dataKey={dataKey} fill="var(--color-accent)" radius={[4, 4, 0, 0]} isAnimationActive={false} />
          : <Line dataKey={dataKey} stroke="var(--color-accent)" strokeWidth={2} dot={{ r: 4 }} isAnimationActive={false} />}
      </Chart>
    </ResponsiveContainer>
  )
}
