import { useEffect, useRef, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { askHint } from '../store/gameSlice.js'

export default function ChatPanel() {
  const dispatch = useDispatch()
  const { chat, hints_left } = useSelector((s) => s.game.data)
  const asking = useSelector((s) => s.game.asking)
  const [message, setMessage] = useState('')
  const log = useRef(null)
  const disabled = asking || hints_left === 0

  useEffect(() => { log.current.scrollTop = log.current.scrollHeight }, [chat.length, asking])

  const submit = async (e) => {
    e.preventDefault()
    const text = message.trim()
    if (!text || disabled) return
    setMessage('')
    const result = await dispatch(askHint(text))
    if (askHint.rejected.match(result)) setMessage(text)
  }

  return (
    <aside className="flex h-[32rem] flex-col rounded-xl bg-slate-900 p-4 lg:h-[40rem]">
      <h2 className="font-bold">🦉 부엉이 오르빈</h2>
      <p className="mb-2 text-xs text-slate-400">남은 질문 {hints_left}회</p>
      <div ref={log} className="flex-1 space-y-2 overflow-y-auto text-sm">
        <p className="mr-6 rounded-lg bg-slate-800 p-2">부엉. 길을 잃었거든 물어보게나.</p>
        {chat.map((c, i) => (
          <div key={i} className="space-y-2">
            <p className="ml-6 rounded-lg bg-amber-700 p-2">{c.question}</p>
            <p className="mr-6 rounded-lg bg-slate-800 p-2">{c.reply}</p>
          </div>
        ))}
        {asking && <p className="text-slate-400">오르빈이 생각 중...</p>}
      </div>
      <form onSubmit={submit} className="mt-2 flex gap-2">
        <input
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          maxLength={300}
          disabled={hints_left === 0}
          aria-label="챗봇에게 질문"
          placeholder="힌트를 물어보세요"
          className="min-w-0 flex-1 rounded-lg border border-slate-600 bg-slate-950 px-3 py-2 text-sm"
        />
        <button disabled={disabled} className="rounded-lg bg-amber-500 px-3 font-bold text-slate-950 disabled:opacity-40">
          전송
        </button>
      </form>
    </aside>
  )
}
