import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { formatNumber } from '../api'
import { axisTick, gridStroke, tooltipProps } from '../chartStyle'

const formatAbs = (value) => formatNumber(Math.abs(value))

export default function AgePyramid({ pyramid }) {
  // muži doleva (záporné hodnoty), nejstarší nahoře
  const data = pyramid.map((row) => ({ ...row, male: -row.male })).reverse()

  return (
    <ResponsiveContainer width="100%" height={460}>
      <BarChart data={data} layout="vertical" stackOffset="sign" barCategoryGap={2}>
        <CartesianGrid horizontal={false} stroke={gridStroke} />
        <XAxis type="number" tickFormatter={formatAbs} tick={axisTick} />
        <YAxis type="category" dataKey="ageGroup" width={52} tick={axisTick} />
        <Tooltip formatter={formatAbs} {...tooltipProps} />
        <Legend formatter={(name) => <span className="text-ink-soft">{name}</span>} />
        <Bar dataKey="male" name="Muži" stackId="pyramid" fill="var(--color-male)" radius={[4, 0, 0, 4]} isAnimationActive={false} />
        <Bar dataKey="female" name="Ženy" stackId="pyramid" fill="var(--color-female)" radius={[0, 4, 4, 0]} isAnimationActive={false} />
      </BarChart>
    </ResponsiveContainer>
  )
}
