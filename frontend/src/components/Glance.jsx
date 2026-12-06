import { ArrowDownOutlined, ArrowUpOutlined, HeartOutlined, HomeOutlined, MinusOutlined, SmileOutlined, SwapOutlined } from '@ant-design/icons'
import { Alert, Card, Col, Flex, Row, Typography } from 'antd'
import { formatNumber } from '../api'
import { useColors } from '../theme'
import IconBadge from './IconBadge'

const ICONS = { births: SmileOutlined, seniors: HeartOutlined, migration: SwapOutlined, dwellings: HomeOutlined }
const ARROWS = { up: ArrowUpOutlined, down: ArrowDownOutlined, flat: MinusOutlined }

// Obec v jednom pohledu: čtyři hlavní témata, šipka a krátký výrok (počítá backend, indicators.buildGlance).
// isSmall: u malé obce upozornění, že jde o malá čísla (stejné pravidlo jako rady, expertRules.isSmall)
export default function Glance({ tiles, isSmall }) {
  const { topic } = useColors()
  return (
    <>
    {isSmall && <Alert type="warning" showIcon style={{ marginBottom: 16 }}
      message="Malá čísla – šipky a srovnání berte jen orientačně, z roku na rok mohou výrazně kolísat (Jirásek, 2025, s. 5)." />}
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
              <Flex align="baseline" gap={6} style={{ marginTop: 12, color, whiteSpace: 'nowrap' }}>
                {Arrow && <Arrow style={{ fontSize: 'clamp(18px, 5vw, 26px)' }} />}
                <span style={{ fontSize: 'clamp(22px, 6vw, 32px)', fontWeight: 700, fontVariantNumeric: 'tabular-nums' }}>{format(t.municipality)}</span>
              </Flex>
              <Typography.Text type="secondary" style={{ display: 'block', fontSize: 12 }}>{t.description}</Typography.Text>
              {t.verdict && <Typography.Text strong style={{ display: 'block', marginTop: 8 }}>{t.verdict}</Typography.Text>}
              <Typography.Text type="secondary" style={{ display: 'block', fontSize: 13 }}>kraj {format(t.region)} · ČR {format(t.country)}</Typography.Text>
            </Card>
          </Col>
        )
      })}
    </Row>
    </>
  )
}
