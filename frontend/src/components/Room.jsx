import { useDispatch, useSelector } from 'react-redux'
import { inspectObject } from '../store/gameSlice.js'

export default function Room() {
  const dispatch = useDispatch()
  const objects = useSelector((s) => s.game.data.objects)

  return (
    <div className="relative h-96 overflow-hidden rounded-2xl border-4 border-amber-900 bg-gradient-to-b from-indigo-950 via-purple-950 to-stone-900 sm:h-[28rem]">
      <div className="absolute inset-x-0 bottom-0 h-2/5 border-t-4 border-amber-950 bg-amber-950/40" />
      {objects.map((o) => (
        <button
          key={o.key}
          onClick={() => dispatch(inspectObject(o.key))}
          style={{ left: `${o.x}%`, top: `${o.y}%` }}
          className="absolute flex -translate-x-1/2 -translate-y-1/2 flex-col items-center rounded-xl p-1 transition hover:scale-110 hover:bg-amber-200/10"
        >
          <span className="text-4xl drop-shadow-[0_0_8px_rgba(251,191,36,0.5)] sm:text-6xl">{o.icon}</span>
          <span className="whitespace-nowrap rounded bg-black/60 px-1.5 text-[11px] sm:text-sm">
            {o.puzzle?.solved ? '✅ ' : ''}{o.name}
          </span>
        </button>
      ))}
    </div>
  )
}
