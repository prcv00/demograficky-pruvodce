// Barevný čtverec s ikonou – vizuální značka tématu
export default function IconBadge({ icon: Icon, color, size = 40 }) {
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center', justifyContent: 'center', flex: 'none',
      width: size, height: size, background: `${color}22`, color, fontSize: size * 0.5,
    }}>
      <Icon />
    </span>
  )
}
