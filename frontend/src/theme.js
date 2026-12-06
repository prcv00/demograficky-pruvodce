// Vzhled na jednom místě: téma Ant Design, barvy témat (světlý / tmavý režim) a styl grafů.
import { theme } from 'antd'
import { createContext, useContext, useEffect, useState } from 'react'
import { flushSync } from 'react-dom'

const STORAGE_KEY = 'themeMode'

function savedMode() {
  try {
    return localStorage.getItem(STORAGE_KEY)
  } catch {
    return null
  }
}

// Režim podle volby uživatele (uložené v prohlížeči), jinak podle systému
export function useThemeMode() {
  const [isDark, setDark] = useState(() => (savedMode() ?? (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) === 'dark')
  const toggle = () => setDark((dark) => {
    try {
      localStorage.setItem(STORAGE_KEY, dark ? 'light' : 'dark')
    } catch { /* bez úložiště se volba jen nezapamatuje */ }
    return !dark
  })
  // Tisk (tlačítko i Ctrl+P) vždy ve světlém režimu
  const [printing, setPrinting] = useState(false)
  useEffect(() => {
    const before = () => flushSync(() => setPrinting(true))
    const after = () => setPrinting(false)
    window.addEventListener('beforeprint', before)
    window.addEventListener('afterprint', after)
    return () => {
      window.removeEventListener('beforeprint', before)
      window.removeEventListener('afterprint', after)
    }
  }, [])
  return { isDark: isDark && !printing, toggle }
}

export const ThemeModeContext = createContext({ isDark: false, toggle: () => {} })
export const useThemeContext = () => useContext(ThemeModeContext)

// Barva každého tématu [světlá, tmavá] – ověřená kategoriální paleta, pevné pořadí
const TOPIC = {
  population: ['#2a78d6', '#3987e5'],
  births: ['#e87ba4', '#d55181'],
  children: ['#eda100', '#c98500'],
  seniors: ['#6250d6', '#9085e9'],
  agingIndex: ['#eb6834', '#d95926'],
  migration: ['#1baf7a', '#199e70'],
  dwellings: ['#008300', '#008300'],
}
const SEX = { male: ['#2a78d6', '#3987e5'], female: ['#eb6834', '#d95926'] }

export const antTheme = (isDark) => ({
  algorithm: isDark ? theme.darkAlgorithm : theme.defaultAlgorithm,
  token: {
    colorPrimary: isDark ? '#3987e5' : '#2a78d6',
    borderRadius: 0, // ostré hrany všude (odvozené poloměry LG, SM, XS jsou pak také 0)
    fontFamily: "'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif",
  },
  // Poloprůhledné karty, aby prosvítalo pozadí se siluetou obce (rozmazání v index.css)
  components: { Card: { colorBgContainer: isDark ? 'rgba(20, 20, 20, 0.72)' : 'rgba(255, 255, 255, 0.8)' } },
})

export function useColors() {
  const { isDark } = useThemeContext()
  const { token } = theme.useToken()
  const pick = (pair) => pair[isDark ? 1 : 0]
  return {
    token,
    topic: (id) => pick(TOPIC[id] ?? TOPIC.population),
    male: pick(SEX.male),
    female: pick(SEX.female),
  }
}

// Společné vlastnosti grafů Recharts z tokenů tématu
export const chartProps = (token) => ({
  axisTick: { fill: token.colorTextSecondary, fontSize: 12 },
  gridStroke: token.colorBorderSecondary,
  tooltip: {
    cursor: { fill: token.colorFillTertiary },
    contentStyle: { backgroundColor: token.colorBgElevated, borderColor: token.colorBorder },
    labelStyle: { color: token.colorText },
  },
})
