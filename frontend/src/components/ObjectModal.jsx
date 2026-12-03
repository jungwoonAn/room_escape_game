import { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { closeModal, submitAnswer } from '../store/gameSlice.js'

export default function ObjectModal() {
  const dispatch = useDispatch()
  const { selected, notice, error, data } = useSelector((s) => s.game)
  const [answer, setAnswer] = useState('')
  const puzzle = data.objects.find((o) => o.key === selected.key)?.puzzle

  const submit = (e) => {
    e.preventDefault()
    if (answer.trim()) dispatch(submitAnswer({ key: puzzle.key, answer: answer.trim() }))
  }

  return (
    <div className="fixed inset-0 z-10 flex items-center justify-center bg-black/70 p-4" onClick={() => dispatch(closeModal())}>
      <div
        role="dialog"
        aria-label={selected.name}
        onClick={(e) => e.stopPropagation()}
        onKeyDown={(e) => e.key === 'Escape' && dispatch(closeModal())}
        className="w-full max-w-md rounded-2xl border border-amber-700 bg-slate-900 p-5"
      >
        <h2 className="mb-2 text-xl font-bold text-amber-300">{selected.name}</h2>
        <p className="whitespace-pre-line">{selected.description}</p>

        {puzzle && !puzzle.solved && (puzzle.locked ? (
          <p className="mt-4 text-slate-400">🔒 {puzzle.required_item}(이)가 필요하다.</p>
        ) : (
          <form onSubmit={submit} className="mt-4 space-y-2">
            <p className="whitespace-pre-line text-amber-100">{puzzle.prompt}</p>
            <div className="flex gap-2">
              <input
                autoFocus
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
                aria-label="정답"
                placeholder="정답 입력"
                className="min-w-0 flex-1 rounded-lg border border-slate-600 bg-slate-950 px-3 py-2"
              />
              <button className="rounded-lg bg-amber-500 px-4 font-bold text-slate-950">확인</button>
            </div>
          </form>
        ))}

        {notice && <p role="status" className="mt-3 text-emerald-300">{notice}</p>}
        {error && <p role="alert" className="mt-3 text-red-400">{error}</p>}
        <button onClick={() => dispatch(closeModal())} className="mt-4 w-full rounded-lg bg-slate-700 py-2">닫기</button>
      </div>
    </div>
  )
}
