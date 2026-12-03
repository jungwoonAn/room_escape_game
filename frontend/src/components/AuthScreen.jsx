import { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { clearError, login, register } from '../store/authSlice.js'
import Rankings from './Rankings.jsx'

const input = 'w-full rounded-lg border border-amber-700 bg-slate-900 px-3 py-2'

export default function AuthScreen() {
  const dispatch = useDispatch()
  const error = useSelector((s) => s.auth.error)
  const [joining, setJoining] = useState(false)
  const [form, setForm] = useState({ username: '', password: '', nickname: '' })
  const [busy, setBusy] = useState(false)

  const field = (name) => ({
    value: form[name],
    onChange: (e) => setForm({ ...form, [name]: e.target.value }),
    required: true,
    className: input,
  })

  const submit = async (e) => {
    e.preventDefault()
    setBusy(true)
    await dispatch((joining ? register : login)(form))
    setBusy(false)
  }

  const toggle = () => {
    setJoining(!joining)
    dispatch(clearError())
  }

  return (
    <main className="mx-auto flex max-w-md flex-col gap-6 p-6 pt-16 text-center">
      <div className="text-7xl">🧙‍♂️</div>
      <h1 className="text-4xl font-bold text-amber-300">마법사의 서재</h1>
      <form onSubmit={submit} className="space-y-2">
        <input {...field('username')} aria-label="아이디" placeholder="아이디 (영문·숫자·_ 4~20자)" autoComplete="username" />
        <input
          {...field('password')}
          type="password"
          minLength={joining ? 8 : undefined}
          aria-label="비밀번호"
          placeholder={joining ? '비밀번호 (8자 이상)' : '비밀번호'}
          autoComplete={joining ? 'new-password' : 'current-password'}
        />
        {joining && <input {...field('nickname')} maxLength={20} aria-label="닉네임" placeholder="닉네임" />}
        {error && <p role="alert" className="text-sm text-red-400">{error}</p>}
        <button disabled={busy} className="w-full rounded-lg bg-amber-500 py-2 font-bold text-slate-950 disabled:opacity-40">
          {joining ? '가입하기' : '로그인'}
        </button>
      </form>
      <button onClick={toggle} className="text-sm text-slate-300 underline">
        {joining ? '이미 계정이 있어요' : '회원가입'}
      </button>
      <Rankings />
    </main>
  )
}
