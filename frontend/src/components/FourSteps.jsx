import { Card, Col, Row, Typography } from 'antd'
import { useColors } from '../theme'

// Čtyři doporučení odborných zdrojů, která platí pro každou obec (rešerše, kap. 3.1)
const STEPS = [
  ['Mít odhad dopředu', 'Nechte si zpracovat demografickou studii, pravidelně ji aktualizujte a navazujte na ni konkrétní rozhodnutí. Jirásek navrhuje, aby prognóza byla povinným podkladem územního plánu.', 'Šrámková, 2026, s. 6; Jirásek, 2025, s. 15'],
  ['Spolupracovat s okolními obcemi', 'Odhad pro širší, dopravně propojené území je spolehlivější než pro jednu malou obec. PAQ Research popisuje šest možností správy škol, od samostatného zřizovatele po svazkové školy.', 'Šrámková, 2026, s. 6; Gargulák, 2025, snímek 16'],
  ['Pružně pracovat s budovami a penězi', 'Zpřesněte skutečné kapacity škol a stavte víceúčelově, aby budova mohla později sloužit jinak, třeba jako komunitní centrum nebo služby pro seniory. Do plánování vybavenosti zapojte i developery, např. přes plánovací smlouvy.', 'Šrámková, 2026, s. 6; Jirásek, 2025, s. 12'],
  ['Komunikovat s občany', 'Změny ve školách i v rozvoji obce vysvětlujte včas a otevřeně a zapojte veřejnost do rozhodování.', 'Jirásek, 2025, s. 12; Šrámková, 2026, s. 6'],
]

export default function FourSteps() {
  const { token } = useColors()
  return (
    <Row gutter={[16, 16]} className="steps">
      {STEPS.map(([title, text, citation], i) => (
        <Col key={title} xs={24} sm={12} lg={6}>
          <Card variant="borderless" style={{ height: '100%' }}>
            <div className="display" style={{ fontSize: 40, lineHeight: 1, color: token.colorPrimary }}>{i + 1}</div>
            <Typography.Title level={5} style={{ margin: '10px 0 6px' }}>{title}</Typography.Title>
            <Typography.Paragraph style={{ marginBottom: 0 }}>
              {text} <a href="#zdroje" style={{ color: token.colorTextSecondary, textDecoration: 'underline' }}>({citation})</a>
            </Typography.Paragraph>
          </Card>
        </Col>
      ))}
    </Row>
  )
}
