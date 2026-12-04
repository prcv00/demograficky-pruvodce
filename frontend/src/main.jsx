import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App as AntApp, ConfigProvider } from 'antd'
import csCZ from 'antd/locale/cs_CZ'
import './index.css'
import App from './App.jsx'
import { antTheme, useDarkMode } from './theme'

function Root() {
  const isDark = useDarkMode()
  return (
    <ConfigProvider locale={csCZ} theme={antTheme(isDark)}>
      <AntApp>
        <App />
      </AntApp>
    </ConfigProvider>
  )
}

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <Root />
  </StrictMode>,
)
