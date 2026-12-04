import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App as AntApp, ConfigProvider } from 'antd'
import csCZ from 'antd/locale/cs_CZ'
import './index.css'
import App from './App.jsx'
import { antTheme, ThemeModeContext, useThemeMode } from './theme'

function Root() {
  const mode = useThemeMode()
  return (
    <ThemeModeContext.Provider value={mode}>
      <ConfigProvider locale={csCZ} theme={antTheme(mode.isDark)}>
        <AntApp>
          <App />
        </AntApp>
      </ConfigProvider>
    </ThemeModeContext.Provider>
  )
}

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <Root />
  </StrictMode>,
)
