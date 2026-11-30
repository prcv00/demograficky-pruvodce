import AdviceCards from './AdviceCards'
import AgePyramid from './AgePyramid'
import IndicatorCard from './IndicatorCard'
import TrendChart from './TrendChart'

const Section = ({ title, note, children }) => (
  <section className="space-y-3">
    <div>
      <h3 className="text-lg font-semibold">{title}</h3>
      {note && <p className="text-sm text-muted">{note}</p>}
    </div>
    {children}
  </section>
)

const Panel = ({ title, children }) => (
  <div className="rounded-xl bg-surface p-4 shadow-sm">
    <h4 className="mb-2 text-sm font-medium text-muted">{title}</h4>
    {children}
  </div>
)

export default function Dashboard({ municipality: m }) {
  const firstYear = m.trend[0]?.year
  return (
    <div className="space-y-8">
      <h2 className="text-2xl font-semibold">
        {m.name} <span className="text-base font-normal text-muted">· okres {m.district} · {m.regionName}</span>
      </h2>

      <Section title="Co z dat vyplývá">
        <AdviceCards advice={m.advice} />
      </Section>

      <Section title="Vybrané ukazatele" note="Každý ukazatel srovnává obec s krajem a s celou ČR.">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {m.cards.map((card) => <IndicatorCard key={card.id} card={card} />)}
        </div>
      </Section>

      <Section title="Vývoj posledních let" note={`Skutečné údaje ${firstYear}–${m.year}, ne předpověď. Předpovědi pro jednotlivé obce jsou málo spolehlivé.`}>
        <div className="grid gap-4 lg:grid-cols-2">
          <Panel title="Počet obyvatel k 31. 12."><TrendChart data={m.trend} dataKey="population" label="Obyvatel" type="line" breakYear={2021} /></Panel>
          <Panel title="Narozené děti za rok"><TrendChart data={m.trend} dataKey="births" label="Narozených" type="bar" /></Panel>
        </div>
        <p className="text-xs text-faint">
          Zdroj: ČSÚ, Databáze MOS. Od roku 2021 ČSÚ počítá počet obyvatel podle výsledků Sčítání 2021 a starší roky zpětně
          nepřepočítává, proto je v řadě v roce 2021 zlom (<a href="https://csu.gov.cz/pocet_obyvatel_m" className="underline">ČSÚ, Počet obyvatel – metodika</a>).
        </p>
      </Section>

      <Section title="Věková pyramida" note="Stav při Sčítání 2021 (obyvatelé s obvyklým pobytem).">
        <Panel title="Počet obyvatel podle věku a pohlaví"><AgePyramid pyramid={m.pyramid} /></Panel>
        <p className="text-xs text-faint">Zdroj: ČSÚ, Sčítání 2021</p>
      </Section>

      <Section title="Kde hledat víc">
        <ul className="list-disc space-y-1 pl-5 text-sm">
          <li>Podrobnější data za obce najdete v <a href="https://datapaq.cz" className="text-accent underline">DataPAQ</a> – tento web je výběr a výklad, ne náhrada.</li>
          <li>Projekce počtu dětí v mateřských školách do roku 2035 (za ORP) připravilo MŠMT: <a href="https://edu.gov.cz/data/projekce-poctu-obyvatel-deti-v-materskych-skolach-a-zaku-pri-nastupu-na-zakladni-a-stredni-skolu-do-roku-2035/" className="text-accent underline">edu.gov.cz – Vzdělávání v datech, Regionální školství</a>.</li>
        </ul>
      </Section>
    </div>
  )
}
