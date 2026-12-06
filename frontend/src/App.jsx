import { Alert, Button, Card, Col, Layout, Row, Spin, Typography } from 'antd'
import { useEffect, useRef, useState } from 'react'
import { getMunicipality } from './api'
import Dashboard from './components/Dashboard'
import Hero from './components/Hero'
import SourcesPage from './components/SourcesPage'
import VillageSkyline from './components/VillageSkyline'
import { useColors } from './theme'

// Proč web existuje: konkrétní údaj a dvě obce z rešerše (Šrámková, 2026; Jirásek, 2025)
const STORIES = [
  ['583413', 'Moravany', 'Za 20 let přibylo asi 2 000 obyvatel. Domy přibývaly rychleji než školy a služby a školce i škole chybí místa.', 'Jirásek, 2025, s. 10–12'],
  ['538442', 'Líbeznice', 'Nechaly si zpracovat prognózu vývoje obyvatel a v územním plánu včas vyhradily místo pro rozšíření školky a školy.', 'Jirásek, 2025, s. 10'],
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

function Intro({ onSelect }) {
  const { token } = useColors()
  return (
    <Card variant="borderless" style={{ margin: '8px 0 48px' }}>
      <Row gutter={[32, 24]}>
        <Col xs={24} lg={10}>
          <div className="display" style={{ fontSize: 64, lineHeight: 1, color: token.colorPrimary }}>97 %</div>
          <Typography.Paragraph style={{ fontSize: 17, margin: '12px 0 0' }}>
            obcí má méně než 8 000 obyvatel. Tyto obce často nemají kapacitu na vlastní demografické studie
            <Typography.Text type="secondary"> (Šrámková, 2026, s. 1)</Typography.Text>. Tento web jim vybere podstatná čísla a vyloží je.
          </Typography.Paragraph>
        </Col>
        <Col xs={24} lg={14}>
          <Typography.Text type="secondary">Dvě obce u velkého města, dva přístupy:</Typography.Text>
          <Row gutter={[16, 16]} style={{ marginTop: 8 }}>
            {STORIES.map(([code, name, text, citation]) => (
              <Col key={code} xs={24} sm={12}>
                <Typography.Title level={4} style={{ margin: 0 }}>{name}</Typography.Title>
                <Typography.Paragraph style={{ margin: '4px 0 8px' }}>
                  {text} <Typography.Text type="secondary">({citation})</Typography.Text>
                </Typography.Paragraph>
                <Button onClick={() => onSelect(code)}>Data obce {name}</Button>
              </Col>
            ))}
          </Row>
        </Col>
      </Row>
    </Card>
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
          {page === 'sources' ? <SourcesPage /> : municipality ? <Dashboard key={municipality.code} municipality={municipality} /> : <Intro onSelect={loadMunicipality} />}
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
