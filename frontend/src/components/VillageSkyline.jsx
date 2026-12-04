import { useThemeContext } from '../theme'

// Pozadí celé stránky: modrý přechod a silueta obce u spodního okraje okna (kopce, domy, kostel, škola, paneláky, stromy).
// Je pevně za obsahem, karty se posouvají přes něj.
const HOUSES = [[40, 70, 46], [150, 54, 38], [330, 64, 44], [470, 48, 34], [760, 70, 48], [900, 52, 36], [1090, 66, 42], [1250, 56, 40], [1350, 70, 46]]
const BLOCKS = [[230, 70, 104], [610, 60, 88], [1170, 56, 96]] // paneláky
const TREES = [[20, 16], [120, 12], [300, 18], [420, 14], [560, 16], [720, 13], [860, 17], [1000, 15], [1150, 12], [1320, 16], [1420, 14]]
const GROUND = 'M0 196 C 240 182, 480 202, 720 190 S 1200 182, 1440 194 V 240 H 0 Z'

const house = ([x, w, h], key) => (
  <g key={key}>
    <rect x={x} y={200 - h} width={w} height={h} />
    <polygon points={`${x - 6},${200 - h} ${x + w / 2},${200 - h - w * 0.45} ${x + w + 6},${200 - h}`} />
  </g>
)

export default function VillageSkyline() {
  const { isDark } = useThemeContext()
  return (
    <div className={isDark ? 'backdrop dark' : 'backdrop'} aria-hidden="true">
    <svg viewBox="0 0 1440 240" preserveAspectRatio="xMidYMax slice"
      style={{ position: 'absolute', bottom: 0, width: '100%', height: 'clamp(140px, 20vw, 280px)' }}>
      <path d="M0 150 C 180 100, 360 140, 560 115 S 960 80, 1160 120 S 1380 105, 1440 112 V 240 H 0 Z" fill="#fff" opacity="0.08" />
      <g fill="#fff" opacity="0.18">
        {BLOCKS.map(([x, w, h], i) => <rect key={i} x={x} y={200 - h} width={w} height={h} />)}
        {/* kostel */}
        <rect x="960" y="128" width="64" height="72" />
        <rect x="1020" y="92" width="26" height="108" />
        <polygon points="1016,92 1033,30 1050,92" />
        {/* škola */}
        <rect x="660" y="140" width="110" height="60" />
        <polygon points="652,140 715,112 778,140" />
      </g>
      <g fill="#fff" opacity="0.32">{HOUSES.map(house)}</g>
      <g fill="#fff" opacity="0.42">
        <path d={GROUND} />
        {TREES.map(([x, r], i) => (
          <g key={i}>
            <rect x={x - 2} y={196 - r} width="4" height={r} />
            <circle cx={x} cy={196 - r * 1.6} r={r} />
          </g>
        ))}
      </g>
    </svg>
    </div>
  )
}
