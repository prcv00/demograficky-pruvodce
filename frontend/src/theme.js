// Vzhled na jednom místě: téma Ant Design, barvy témat (světlý / tmavý režim) a styl grafů.
import { theme } from 'antd'
import { useEffect, useState } from 'react'

const DARK_QUERY = '(prefers-color-scheme: dark)'

export function useDarkMode() {
  const [isDark, setDark] = useState(() => window.matchMedia(DARK_QUERY).matches)
  useEffect(() => {
    const media = window.matchMedia(DARK_QUERY)
    const update = (e) => setDark(e.matches)
    media.addEventListener('change', update)
    return () => media.removeEventListener('change', update)
  }, [])
  return isDark
}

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
    borderRadiusLG: 16,
    fontFamily: "'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif",
  },
})

export function useColors() {
  const isDark = useDarkMode()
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
    contentStyle: { backgroundColor: token.colorBgElevated, borderColor: token.colorBorder, borderRadius: 8 },
    labelStyle: { color: token.colorText },
  },
})
