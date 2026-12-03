import { useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import AuthScreen from './components/AuthScreen.jsx'
import ChatPanel from './components/ChatPanel.jsx'
import Inventory from './components/Inventory.jsx'
import ObjectModal from './components/ObjectModal.jsx'
import Result from './components/Result.jsx'
import Room from './components/Room.jsx'
import StartScreen from './components/StartScreen.jsx'
import { formatTime } from './format.js'
import { loadUser, logout } from './store/authSlice.js'
import { leaveGame, refreshGame, resumeGame, tick } from './store/gameSlice.js'

export default function App() {
  const dispatch = useDispatch()
  const { data: game, selected, error } = useSelector((s) => s.game)
  const { user, ready, error: authError } = useSelector((s) => s.auth)
  const playing = game?.status === 'playing'
  const timeUp = playing && game.remaining_seconds === 0

  const userId = user?.id
  useEffect(() => { dispatch(loadUser()) }, [dispatch])
  useEffect(() => { if (userId) dispatch(resumeGame()) }, [userId, dispatch])

  useEffect(() => {
    if (!playing) return
    const timer = setInterval(() => dispatch(tick()), 1000)
    // 탭이 백그라운드에 있으면 타이머가 느려지므로 서버 시간으로 다시 맞춤
    const sync = () => !document.hidden && dispatch(refreshGame())
    document.addEventListener('visibilitychange', sync)
    return () => {
      clearInterval(timer)
      document.removeEventListener('visibilitychange', sync)
    }
  }, [playing, dispatch])

  // 시간 종료 판정은 서버가 함
  useEffect(() => {
    if (!timeUp) return
    const timer = setInterval(() => dispatch(refreshGame()), 1000)
    return () => clearInterval(timer)
  }, [timeUp, dispatch])

  if (!ready) return <p className="p-10 text-center">불러오는 중...</p>
  if (!user) return <AuthScreen />
  if (!game) return <StartScreen />
  if (!playing) return <Result />

  return (
    <main className="mx-auto max-w-6xl p-4">
      <header className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <h1 className="text-2xl font-bold text-amber-300">🧙 {game.theme.name}</h1>
        <div className="flex items-center gap-4">
          <span>봉인 {game.solved_count}/{game.total_puzzles}</span>
          <span className={`font-mono text-2xl ${game.remaining_seconds < 60 ? 'animate-pulse text-red-400' : ''}`}>
            ⏳ {formatTime(game.remaining_seconds)}
          </span>
          <button onClick={() => dispatch(leaveGame())} className="text-sm text-slate-400 underline">포기</button>
          <button onClick={() => dispatch(logout())} className="text-sm text-slate-400 underline">로그아웃</button>
        </div>
      </header>
      {(error || authError) && <p role="alert" className="mb-3 rounded bg-red-900/60 p-2 text-sm">{error || authError}</p>}
      <div className="grid gap-4 lg:grid-cols-[1fr_20rem]">
        <section className="space-y-4">
          <p className="text-sm text-slate-300">{game.theme.intro}</p>
          <Room />
          <Inventory />
        </section>
        <ChatPanel />
      </div>
      {selected && <ObjectModal key={selected.key} />}
    </main>
  )
}
