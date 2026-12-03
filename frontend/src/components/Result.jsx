import { useDispatch, useSelector } from 'react-redux'
import { formatTime } from '../format.js'
import { leaveGame } from '../store/gameSlice.js'
import Rankings from './Rankings.jsx'

export default function Result() {
  const dispatch = useDispatch()
  const game = useSelector((s) => s.game.data)
  const escaped = game.status === 'escaped'

  return (
    <main className="mx-auto flex max-w-md flex-col gap-6 p-6 pt-16 text-center">
      <div className="text-7xl">{escaped ? '🎉' : '⌛'}</div>
      <h1 className="text-3xl font-bold text-amber-300">{escaped ? '탈출 성공!' : '시간 초과'}</h1>
      <p>
        {escaped
          ? `${game.nickname}님, ${formatTime(game.elapsed_seconds)} 만에 서재를 빠져나왔습니다.`
          : '모래시계가 모두 떨어졌습니다. 서재의 문은 다시 봉인되었습니다.'}
      </p>
      <Rankings />
      <button onClick={() => dispatch(leaveGame())} className="rounded-lg bg-amber-500 py-2 font-bold text-slate-950">
        처음으로
      </button>
    </main>
  )
}
