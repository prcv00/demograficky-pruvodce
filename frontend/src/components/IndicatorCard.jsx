import { Card, Collapse, Typography } from 'antd'
import { formatNumber } from '../api'
import { useColors } from '../theme'
import ComparisonBars from './ComparisonBars'

const small = { fontSize: 12, display: 'block' }

export default function IndicatorCard({ card }) {
  const { topic } = useColors()
  const color = topic(card.id)
  return (
    <Card variant="borderless" style={{ height: '100%', borderTop: `4px solid ${color}` }} styles={{ body: { display: 'flex', flexDirection: 'column', height: '100%' } }}>
      <Typography.Text type="secondary">{card.title}</Typography.Text>
      <div style={{ fontSize: 34, fontWeight: 700, marginTop: 8, fontVariantNumeric: 'tabular-nums' }}>
        {formatNumber(card.value, { unit: card.unit })}
      </div>
      <ComparisonBars comparison={card.comparisons[0]} color={color} />
      <Typography.Paragraph style={{ marginTop: 16, marginBottom: 0 }}>{card.meaning}</Typography.Paragraph>

      {(card.detail || card.note || card.comparisons.length > 1) && (
        <Collapse ghost size="small" style={{ margin: '8px -8px 0' }} items={[{
          key: 'more',
          label: <Typography.Text type="secondary" style={{ fontSize: 13 }}>Podrobnosti</Typography.Text>,
          children: (
            <>
              {card.detail && <Typography.Text type="secondary" style={small}>{card.detail}</Typography.Text>}
              {card.comparisons.slice(1).map((c) => <ComparisonBars key={c.label} comparison={c} color={color} />)}
              {card.note && <Typography.Text type="secondary" style={{ ...small, marginTop: 8 }}>Pozn.: {card.note}</Typography.Text>}
            </>
          ),
        }]} />
      )}
      <Typography.Text type="secondary" style={{ ...small, marginTop: 'auto', paddingTop: 12, opacity: 0.8 }}>Zdroj: {card.source}</Typography.Text>
    </Card>
  )
}
