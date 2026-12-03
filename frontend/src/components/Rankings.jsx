import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { formatTime } from '../format.js'

export default function Rankings() {
  const [rows, setRows] = useState([])
  useEffect(() => { api.rankings().then(setRows).catch(() => {}) }, [])
  if (!rows.length) return null

  return (
    <section className="rounded-xl bg-slate-900 p-4">
      <h2 className="mb-2 font-bold">🏆 탈출 랭킹</h2>
      <ol className="space-y-1 text-sm">
        {rows.map((r, i) => (
          <li key={i} className="flex justify-between">
            <span>{i + 1}. {r.nickname}</span>
            <span className="font-mono">{formatTime(r.elapsed_seconds)} · 힌트 {r.hints_used}</span>
          </li>
        ))}
      </ol>
    </section>
  )
}
