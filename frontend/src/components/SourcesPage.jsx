import { Card, Typography } from 'antd'

const REFERENCES = [
  ['Český statistický úřad. (2023). ', 'Projekce obyvatelstva České republiky – 2023–2100', ' (kód 130139-23).', 'https://csu.gov.cz/csu/czso/projekce-obyvatelstva-ceske-republiky-2023-2100'],
  ['Gargulák, K. (2025, listopad 20). ', 'Dostupná data ke změnám ve školství – demografie, budoucí vývoj a možnosti spolupráce obcí', '.', 'https://www.smocr.cz/Shared/Clanky/15834/paq-research-dostupna-data-ke-skolstvi-ppt-20-11-2025.pdf'],
  ['Jirásek, P. (2025). Demografické prognózy jako nástroj pro územní plánování v ČR: metody, příklady a legislativa. ', 'Urbanismus a územní rozvoj, 28', '(2), 4–17.'],
  ['Šrámková, N. (2026). ', 'Plné třídy i prázdné lavice: Výzvy demografického vývoje pro české školství', ' [Resumé analýzy, Audit vzdělávacího systému 2025]. EDUin.', 'https://www.eduin.cz/app/uploads/2026/03/AUDIT_2025_demografie_resume.pdf'],
  ['World Health Organization. (2007). ', 'Global age-friendly cities: A guide', '.', 'https://www.who.int/publications/i/item/9789241547307'],
  ['UN-Habitat. (2025). ', 'SDG indicator metadata: Indicator 11.3.1', '.', 'https://unstats.un.org/sdgs/metadata/files/Metadata-11-03-01.pdf'],
  ['PAQ Research. (2026). ', 'DataPAQ – prohlížečka regionálních dat', '.', 'https://datapaq.cz/'],
]

const DATA = [
  ['Databáze MOS – otevřená data (počet obyvatel, narození, stěhování, věk 0–14 a 65+, dokončené byty, mateřské školy; 2015–2025)', 'https://csu.gov.cz/produkty/databaze-mos-otevrena-data'],
  ['Výsledky Sčítání 2021 – otevřená data (věk obyvatel, stav k 26. 3. 2021)', 'https://csu.gov.cz/produkty/vysledky-scitani-2021-otevrena-data'],
  ['Počet obyvatel – metodika (zlom v řadě po Sčítání 2021)', 'https://csu.gov.cz/pocet_obyvatel_m'],
]

export default function SourcesPage() {
  return (
    <Card variant="borderless" style={{ maxWidth: 860, margin: '24px 0 48px' }}>
      <Typography.Title className="display" level={2} style={{ marginTop: 0 }}>Zdroje</Typography.Title>
      {REFERENCES.map(([before, italic, after, url]) => (
        <Typography.Paragraph key={italic} style={{ paddingLeft: 32, textIndent: -32 }}>
          {before}<i>{italic}</i>{after}{' '}
          {url && <a href={url} style={{ wordBreak: 'break-all' }}>{url}</a>}
        </Typography.Paragraph>
      ))}

      <Typography.Title level={4}>Data: Český statistický úřad</Typography.Title>
      <ul>
        {DATA.map(([label, url]) => <li key={url}><a href={url}>{label}</a></li>)}
      </ul>
      <Typography.Paragraph type="secondary">
        Hodnoty za kraj a ČR jsou spočítané ze stejných dat a za stejný rok jako hodnoty obce. Údaje ze Sčítání 2021 se týkají
        obyvatel s obvyklým pobytem, ostatní údaje obyvatel s trvalým pobytem k 31. 12. Věk po jednotlivých letech (děti 3–5
        a 6–14 let) ČSÚ zveřejňuje jen za obce s 1 000 a více obyvateli. Od roku 2021 ČSÚ počítá počet obyvatel podle výsledků Sčítání 2021 a starší roky zpětně nepřepočítává, proto je v řadě počtu obyvatel v roce 2021 zlom.
      </Typography.Paragraph>

      <Typography.Title level={4}>Využití umělé inteligence</Typography.Title>
      <Typography.Paragraph type="secondary">
        Web vznikl s využitím nástroje umělé inteligence Claude Code (Anthropic), a to pro programování, zpracování dat
        a formulaci textů podle pokynů autora. Výběr ukazatelů, doporučení a jejich zdroje vychází z rešeršní studie autora,
        který výstupy kontroloval a za obsah odpovídá.
      </Typography.Paragraph>
    </Card>
  )
}
