import { BulbOutlined, EnvironmentOutlined, LineChartOutlined, LinkOutlined, PieChartOutlined, TableOutlined } from '@ant-design/icons'
import { Card, Col, Flex, Row, Statistic, Typography } from 'antd'
import { formatNumber } from '../api'
import { useColors } from '../theme'
import AdviceCards from './AdviceCards'
import AgePyramid from './AgePyramid'
import IndicatorCard from './IndicatorCard'
import TrendChart from './TrendChart'

const { Title, Text, Paragraph } = Typography

function Section({ icon: Icon, title, note, children }) {
  return (
    <section className="on-backdrop" style={{ marginTop: 40 }}>
      <Title level={3} style={{ marginBottom: note ? 0 : 16 }}><Icon style={{ marginRight: 10, opacity: 0.6 }} />{title}</Title>
      {note && <Paragraph type="secondary" style={{ marginBottom: 16 }}>{note}</Paragraph>}
      {children}
    </section>
  )
}

const Source = ({ children }) => <Text type="secondary" className="on-backdrop" style={{ display: 'block', fontSize: 12, marginTop: 8 }}>{children}</Text>

// Barevný pruh se jménem obce a třemi hlavními čísly (z karet ukazatelů)
function MunicipalityBanner({ m }) {
  const { token } = useColors()
  const card = (id) => m.cards.find((c) => c.id === id)
  const change = card('population').comparisons[0]
  const stats = [
    ['Obyvatel', formatNumber(card('population').value)],
    [change.label, formatNumber(change.municipality, { unit: '%', signed: true })],
    ['Index stáří', formatNumber(card('agingIndex').value)],
  ]
  return (
    <Card variant="borderless" style={{ background: `linear-gradient(120deg, ${token.colorPrimaryBg}, ${token.colorBgContainer})` }}>
      <Row gutter={[24, 16]} align="middle">
        <Col xs={24} md={10}>
          <Title className="display" level={2} style={{ margin: 0, fontSize: 40 }}>{m.name}</Title>
          <Text type="secondary"><EnvironmentOutlined /> okres {m.district} · {m.regionName}</Text>
        </Col>
        {stats.map(([title, value]) => (
          <Col key={title} xs={8} md={Math.floor(14 / 3)}>
            <Statistic title={title} value={value} valueStyle={{ fontWeight: 700 }} />
          </Col>
        ))}
      </Row>
    </Card>
  )
}

export default function Dashboard({ municipality: m }) {
  const { topic } = useColors()
  const firstYear = m.trend[0]?.year
  return (
    <div style={{ paddingBottom: 48 }}>
      <MunicipalityBanner m={m} />

      <Section icon={BulbOutlined} title="Co z dat vyplývá">
        <AdviceCards advice={m.advice} />
      </Section>

      <Section icon={TableOutlined} title="Vybrané ukazatele" note="Každý ukazatel srovnává obec s krajem a s celou ČR.">
        <Row gutter={[16, 16]}>
          {m.cards.map((card) => <Col key={card.id} xs={24} sm={12} lg={8}><IndicatorCard card={card} /></Col>)}
        </Row>
      </Section>

      <Section icon={LineChartOutlined} title="Vývoj posledních let" note={`Skutečné údaje ${firstYear}–${m.year}, ne předpověď. Předpovědi pro jednotlivé obce jsou málo spolehlivé.`}>
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={12}>
            <Card variant="borderless" title="Počet obyvatel k 31. 12.">
              <TrendChart data={m.trend} dataKey="population" label="Obyvatel" type="line" color={topic('population')} breakYear={2021} />
            </Card>
          </Col>
          <Col xs={24} lg={12}>
            <Card variant="borderless" title="Narozené děti za rok">
              <TrendChart data={m.trend} dataKey="births" label="Narozených" type="bar" color={topic('births')} />
            </Card>
          </Col>
        </Row>
        <Source>
          Zdroj: ČSÚ, Databáze MOS. Od roku 2021 ČSÚ počítá počet obyvatel podle výsledků Sčítání 2021 a starší roky zpětně
          nepřepočítává, proto je v řadě v roce 2021 zlom (<a href="https://csu.gov.cz/pocet_obyvatel_m">ČSÚ, Počet obyvatel – metodika</a>).
        </Source>
      </Section>

      <Section icon={PieChartOutlined} title="Věková pyramida" note="Stav při Sčítání 2021 (obyvatelé s obvyklým pobytem).">
        <Card variant="borderless" title="Počet obyvatel podle věku a pohlaví"><AgePyramid pyramid={m.pyramid} /></Card>
        <Source>Zdroj: ČSÚ, Sčítání 2021</Source>
      </Section>

      <Section icon={LinkOutlined} title="Kde hledat víc">
        <Card variant="borderless">
          <Flex vertical gap={8}>
            <Text>Podrobnější data za obce najdete v <a href="https://datapaq.cz">DataPAQ</a> – tento web je výběr a výklad, ne náhrada.</Text>
            <Text>Projekce počtu dětí v mateřských školách do roku 2035 (za ORP) připravilo MŠMT: <a href="https://edu.gov.cz/data/projekce-poctu-obyvatel-deti-v-materskych-skolach-a-zaku-pri-nastupu-na-zakladni-a-stredni-skolu-do-roku-2035/">edu.gov.cz – Vzdělávání v datech, Regionální školství</a>.</Text>
          </Flex>
        </Card>
      </Section>
    </div>
  )
}
