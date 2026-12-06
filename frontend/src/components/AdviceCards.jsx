import { Card, Col, Row, Tag, Typography } from 'antd'
import { useColors } from '../theme'

const KIND = {
  advice: { label: 'Doporučení', color: (t) => t.colorPrimary },
  caution: { label: 'Upozornění', color: (t) => t.colorWarning },
  hint: { label: 'Orientačně', color: (t) => t.colorTextSecondary },
  info: { label: 'Pro informaci', color: (t) => t.colorTextSecondary },
}

export default function AdviceCards({ advice }) {
  const { token } = useColors()
  if (!advice.length) return <Typography.Text type="secondary">Pro tuto obec nemáme žádné doporučení – vývoj odpovídá kraji.</Typography.Text>

  return (
    <Row gutter={[16, 16]}>
      {advice.map((item) => {
        const kind = KIND[item.kind]
        const color = kind.color(token)
        return (
          <Col key={item.id} xs={24} md={12}>
            <Card variant="borderless" style={{ height: '100%', borderLeft: `4px solid ${color}` }}>
              <Tag color={item.kind === 'caution' ? 'warning' : item.kind === 'advice' ? 'processing' : 'default'} bordered={false}>{kind.label}</Tag>
              <Typography.Title level={5} style={{ margin: '6px 0 4px' }}>{item.title}</Typography.Title>
              <Typography.Text type="secondary">{item.reason}</Typography.Text>
              {item.text && (
                <Typography.Paragraph style={{ margin: '8px 0 0' }}>
                  {item.text}{' '}
                  {item.citation && <a href="#zdroje" style={{ color: token.colorTextSecondary, textDecoration: 'underline' }}>({item.citation})</a>}
                </Typography.Paragraph>
              )}
            </Card>
          </Col>
        )
      })}
    </Row>
  )
}
