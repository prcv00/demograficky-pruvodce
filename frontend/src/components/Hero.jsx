import { BarChartOutlined, MoonOutlined, SunOutlined } from '@ant-design/icons'
import { Button, Flex, Typography } from 'antd'
import MunicipalitySearch from './MunicipalitySearch'
import { useThemeContext } from '../theme'

// Kontrastní obce z rešerše pro prezentaci
const SHOWCASE = [
  { code: '583413', name: 'Moravany', note: 'rychlý růst' },
  { code: '538442', name: 'Líbeznice', note: 'růst s plánováním' },
  { code: '555215', name: 'Jáchymov', note: 'úbytek obyvatel' },
]

const white = { color: '#fff' }

export default function Hero({ page, onSelect }) {
  const isSources = page === 'sources'
  const { isDark, toggle } = useThemeContext()
  return (
    <header style={{ position: 'relative' }}>
      <div className="page" style={{ paddingTop: 20, paddingBottom: isSources ? 8 : 56 }}>
        <Flex justify="space-between" align="center" gap={16}>
          <a href="#" style={{ ...white, fontWeight: 600, fontSize: 16 }}><BarChartOutlined /> Demografický průvodce starosty</a>
          <Flex align="center" gap={8}>
            <a href={isSources ? '#' : '#zdroje'} style={white}>{isSources ? '← Zpět na průvodce' : 'Zdroje'}</a>
            <Button type="text" style={white} icon={isDark ? <SunOutlined /> : <MoonOutlined />} onClick={toggle}
              aria-label={isDark ? 'Přepnout na světlý režim' : 'Přepnout na tmavý režim'} title={isDark ? 'Světlý režim' : 'Tmavý režim'} />
          </Flex>
        </Flex>

        {!isSources && (
          <Flex vertical gap={20} style={{ marginTop: 48, maxWidth: 760 }}>
            <Typography.Title className="display" style={{ ...white, margin: 0, fontSize: 'clamp(32px, 5vw, 52px)', lineHeight: 1.1 }}>
              Co by měl o svých obyvatelích vědět každý starosta
            </Typography.Title>
            <Typography.Paragraph style={{ color: 'rgba(255,255,255,0.85)', fontSize: 18, margin: 0 }}>
              Několik podstatných čísel o obyvatelích vaší obce, srovnání s krajem a s Českem a co z nich může plynout pro plánování.
            </Typography.Paragraph>
            <MunicipalitySearch onSelect={onSelect} />
            <Flex wrap gap={8} align="center">
              <span style={{ color: 'rgba(255,255,255,0.75)' }}>Ukázkové obce:</span>
              {SHOWCASE.map((s) => (
                <Button key={s.code} ghost style={{ color: '#fff', borderColor: 'rgba(255,255,255,0.7)' }} onClick={() => onSelect(s.code)}>
                  {s.name} <span style={{ opacity: 0.7 }}>· {s.note}</span>
                </Button>
              ))}
            </Flex>
          </Flex>
        )}
      </div>
    </header>
  )
}
