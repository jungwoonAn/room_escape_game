import { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { clearError, logout, withdraw } from '../store/authSlice.js'
import { startGame } from '../store/gameSlice.js'
import Rankings from './Rankings.jsx'

export default function StartScreen() {
  const dispatch = useDispatch()
  const user = useSelector((s) => s.auth.user)
  const authError = useSelector((s) => s.auth.error)
  const gameError = useSelector((s) => s.game.error)
  const [leaving, setLeaving] = useState(false)
  const [password, setPassword] = useState('')
  const error = authError || gameError

  const submit = (e) => {
    e.preventDefault()
    dispatch(withdraw(password))
  }

  const toggle = () => {
    setLeaving(!leaving)
    setPassword('')
    dispatch(clearError())
  }

  return (
    <main className="mx-auto flex max-w-md flex-col gap-6 p-6 pt-16 text-center">
      <div className="text-7xl">🧙‍♂️</div>
      <h1 className="text-4xl font-bold text-amber-300">마법사의 서재</h1>
      <p className="text-slate-300">{user.nickname}님 · 제한 시간 20분 · 봉인 4개를 풀고 탈출하세요</p>
      <button onClick={() => dispatch(startGame())} className="rounded-lg bg-amber-500 py-3 font-bold text-slate-950 hover:bg-amber-400">
        입장하기
      </button>
      {error && <p role="alert" className="text-sm text-red-400">{error}</p>}
      <Rankings />
      <div className="flex justify-center gap-6 text-sm text-slate-400">
        <button onClick={() => dispatch(logout())} className="underline">로그아웃</button>
        <button onClick={toggle} className="underline">회원탈퇴</button>
      </div>
      {leaving && (
        <form onSubmit={submit} className="space-y-2 rounded-xl border border-red-800 p-4">
          <p className="text-sm text-red-300">계정과 게임 기록, 랭킹이 모두 삭제되며 되돌릴 수 없습니다.</p>
          <input
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            aria-label="탈퇴 확인 비밀번호"
            placeholder="비밀번호 확인"
            autoComplete="current-password"
            className="w-full rounded-lg border border-slate-600 bg-slate-950 px-3 py-2"
          />
          <div className="flex gap-2">
            <button type="button" onClick={toggle} className="flex-1 rounded-lg bg-slate-700 py-2">취소</button>
            <button className="flex-1 rounded-lg bg-red-700 py-2 font-bold">탈퇴하기</button>
          </div>
        </form>
      )}
    </main>
  )
}
