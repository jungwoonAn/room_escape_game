import { useSelector } from 'react-redux'

export default function Inventory() {
  const items = useSelector((s) => s.game.data.inventory)

  return (
    <div className="rounded-xl bg-slate-900 p-4">
      <h2 className="mb-2 font-bold">🎒 인벤토리</h2>
      {items.length === 0 && <p className="text-sm text-slate-400">아직 아무것도 없다.</p>}
      <ul className="grid gap-2 sm:grid-cols-3">
        {items.map((i) => (
          <li key={i.key} className="rounded-lg border border-amber-800 p-2">
            <div className="font-bold">{i.icon} {i.name}</div>
            <div className="text-xs text-slate-300">{i.description}</div>
          </li>
        ))}
      </ul>
    </div>
  )
}
