import { ArrowDownOutlined, ArrowUpOutlined, HeartOutlined, HomeOutlined, MinusOutlined, SmileOutlined, SwapOutlined } from '@ant-design/icons'
import { Card, Col, Flex, Row, Typography } from 'antd'
import { formatNumber } from '../api'
import { useColors } from '../theme'
import IconBadge from './IconBadge'

const ICONS = { births: SmileOutlined, seniors: HeartOutlined, migration: SwapOutlined, dwellings: HomeOutlined }
const ARROWS = { up: ArrowUpOutlined, down: ArrowDownOutlined, flat: MinusOutlined }

// Obec v jednom pohledu: čtyři hlavní témata, šipka a krátký výrok (počítá backend, indicators.buildGlance)
export default function Glance({ tiles }) {
  const { topic } = useColors()
  return (
    <Row gutter={[16, 16]} className="glance">
      {tiles.map((t) => {
        const color = topic(t.id)
        const Arrow = ARROWS[t.direction]
        const format = (value) => formatNumber(value, { unit: t.unit, signed: t.signed })
        return (
          <Col key={t.id} xs={12} lg={6}>
            <Card variant="borderless" style={{ height: '100%', borderTop: `4px solid ${color}` }}>
              <Flex align="center" gap={10}>
                <IconBadge icon={ICONS[t.id]} color={color} size={36} />
                <Typography.Text strong>{t.title}</Typography.Text>
              </Flex>
              <Flex align="baseline" gap={8} style={{ marginTop: 12, color }}>
                {Arrow && <Arrow style={{ fontSize: 26 }} />}
                <span style={{ fontSize: 32, fontWeight: 700, fontVariantNumeric: 'tabular-nums' }}>{format(t.municipality)}</span>
              </Flex>
              <Typography.Text type="secondary" style={{ display: 'block', fontSize: 12 }}>{t.description}</Typography.Text>
              {t.verdict && <Typography.Text strong style={{ display: 'block', marginTop: 8 }}>{t.verdict}</Typography.Text>}
              <Typography.Text type="secondary" style={{ display: 'block', fontSize: 13 }}>kraj {format(t.region)} · ČR {format(t.country)}</Typography.Text>
            </Card>
          </Col>
        )
      })}
    </Row>
  )
}
