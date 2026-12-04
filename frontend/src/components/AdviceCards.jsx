import { BulbOutlined, InfoCircleOutlined, SearchOutlined, WarningOutlined } from '@ant-design/icons'
import { Card, Col, Flex, Row, Tag, Typography } from 'antd'
import { useColors } from '../theme'
import IconBadge from './IconBadge'

const KIND = {
  advice: { label: 'Doporučení', icon: BulbOutlined, color: (t) => t.colorPrimary },
  caution: { label: 'Upozornění', icon: WarningOutlined, color: (t) => t.colorWarning },
  hint: { label: 'Orientačně', icon: SearchOutlined, color: (t) => t.colorTextSecondary },
  info: { label: 'Pro informaci', icon: InfoCircleOutlined, color: (t) => t.colorTextSecondary },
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
              <Flex gap={14} align="flex-start">
                <IconBadge icon={kind.icon} color={color} size={44} />
                <div>
                  <Tag color={item.kind === 'caution' ? 'warning' : item.kind === 'advice' ? 'processing' : 'default'} bordered={false}>{kind.label}</Tag>
                  <Typography.Title level={5} style={{ margin: '6px 0 4px' }}>{item.title}</Typography.Title>
                  <Typography.Text type="secondary">{item.reason}</Typography.Text>
                  {item.text && (
                    <Typography.Paragraph style={{ margin: '8px 0 0' }}>
                      {item.text}{' '}
                      {item.citation && <a href="#zdroje" style={{ color: token.colorTextSecondary, textDecoration: 'underline' }}>({item.citation})</a>}
                    </Typography.Paragraph>
                  )}
                </div>
              </Flex>
            </Card>
          </Col>
        )
      })}
    </Row>
  )
}
