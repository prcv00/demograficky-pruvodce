import { BarChartOutlined, BulbOutlined, SearchOutlined } from '@ant-design/icons'
import { Alert, Card, Col, Layout, Row, Spin, Typography } from 'antd'
import { useEffect, useRef, useState } from 'react'
import { getMunicipality } from './api'
import Dashboard from './components/Dashboard'
import Hero from './components/Hero'
import IconBadge from './components/IconBadge'
import SourcesPage from './components/SourcesPage'
import VillageSkyline from './components/VillageSkyline'
import { useColors } from './theme'

const STEPS = [
  [SearchOutlined, 'Vyhledejte svou obec', 'Data za všech 6 258 obcí z otevřených dat Českého statistického úřadu.'],
  [BarChartOutlined, 'Porovnejte s krajem a Českem', 'Několik vybraných ukazatelů, ke každému srovnání a věta o tom, co znamená.'],
  [BulbOutlined, 'Projděte doporučení', 'Co z čísel může plynout pro školy, služby a výstavbu – vždy s odkazem na zdroj.'],
]

const usePage = () => {
  const [hash, setHash] = useState(window.location.hash)
  useEffect(() => {
    const update = () => setHash(window.location.hash)
    window.addEventListener('hashchange', update)
    return () => window.removeEventListener('hashchange', update)
  }, [])
  return hash === '#zdroje' ? 'sources' : 'dashboard'
}

function Intro() {
  const { token } = useColors()
  return (
    <Row gutter={[16, 16]} style={{ padding: '8px 0 48px' }}>
      {STEPS.map(([icon, title, text], i) => (
        <Col key={title} xs={24} md={8}>
          <Card variant="borderless" style={{ height: '100%' }}>
            <IconBadge icon={icon} color={token.colorPrimary} size={48} />
            <Typography.Title level={4} style={{ marginTop: 16 }}>{i + 1}. {title}</Typography.Title>
            <Typography.Text type="secondary">{text}</Typography.Text>
          </Card>
        </Col>
      ))}
    </Row>
  )
}

export default function App() {
  const page = usePage()
  const [municipality, setMunicipality] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const contentRef = useRef(null)

  const loadMunicipality = (code) => {
    setError(null)
    setLoading(true)
    window.location.hash = ''
    getMunicipality(code)
      .then((data) => {
        setMunicipality(data)
        contentRef.current?.scrollIntoView({ behavior: 'smooth' })
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }

  return (
    <Layout style={{ minHeight: '100vh', background: 'transparent' }}>
      <VillageSkyline />
      <Hero page={page} onSelect={loadMunicipality} />
      <Layout.Content className="page" style={{ width: '100%', boxSizing: 'border-box', position: 'relative' }} ref={contentRef}>
        {error && <Alert type="error" showIcon message={error} style={{ marginBottom: 16 }} />}
        <Spin spinning={loading}>
          {page === 'sources' ? <SourcesPage /> : municipality ? <Dashboard municipality={municipality} /> : <Intro />}
        </Spin>
      </Layout.Content>
      <Layout.Footer className="on-backdrop" style={{ textAlign: 'center', background: 'transparent', position: 'relative', paddingTop: 120 }}>
        <Typography.Text type="secondary">
          Demografický průvodce starosty · semestrální práce, VŠE FIS 2026 · Data: Český statistický úřad · <a href="#zdroje">Zdroje</a>
        </Typography.Text>
      </Layout.Footer>
    </Layout>
  )
}
