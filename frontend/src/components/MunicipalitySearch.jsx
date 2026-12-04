import { SearchOutlined } from '@ant-design/icons'
import { AutoComplete, Input } from 'antd'
import { useEffect, useState } from 'react'
import { searchMunicipalities } from '../api'

export default function MunicipalitySearch({ onSelect }) {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])

  useEffect(() => {
    if (query.length < 2) return setResults([])
    const timer = setTimeout(() => searchMunicipalities(query).then(setResults).catch(() => setResults([])), 250)
    return () => clearTimeout(timer)
  }, [query])

  const options = results.map((m) => ({ value: m.code, label: <span>{m.name} <span style={{ opacity: 0.6 }}>· okres {m.district}</span></span> }))

  return (
    <AutoComplete
      value={query}
      options={options}
      onSearch={setQuery}
      onSelect={(code) => { onSelect(code); setQuery('') }}
      style={{ width: '100%', maxWidth: 560 }}
    >
      <Input size="large" prefix={<SearchOutlined />} placeholder="Vyhledejte svou obec…" aria-label="Vyhledat obec" allowClear />
    </AutoComplete>
  )
}
