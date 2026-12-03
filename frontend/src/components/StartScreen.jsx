import { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { startGame } from '../store/gameSlice.js'
import Rankings from './Rankings.jsx'

export default function StartScreen() {
  const dispatch = useDispatch()
  const error = useSelector((s) => s.game.error)
  const [nickname, setNickname] = useState('')

  const submit = (e) => {
    e.preventDefault()
    if (nickname.trim()) dispatch(startGame(nickname.trim()))
  }

  return (
    <main className="mx-auto flex max-w-md flex-col gap-6 p-6 pt-16 text-center">
      <div className="text-7xl">🧙‍♂️</div>
      <h1 className="text-4xl font-bold text-amber-300">마법사의 서재</h1>
      <p className="text-slate-300">제한 시간 20분 · 봉인 4개를 풀고 탈출하세요</p>
      <form onSubmit={submit} className="flex gap-2">
        <input
          value={nickname}
          onChange={(e) => setNickname(e.target.value)}
          maxLength={20}
          placeholder="닉네임"
          aria-label="닉네임"
          className="min-w-0 flex-1 rounded-lg border border-amber-700 bg-slate-900 px-3 py-2"
        />
        <button className="rounded-lg bg-amber-500 px-4 py-2 font-bold text-slate-950 hover:bg-amber-400">
          입장하기
        </button>
      </form>
      {error && <p role="alert" className="text-sm text-red-400">{error}</p>}
      <Rankings />
    </main>
  )
}
