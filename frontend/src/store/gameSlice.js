import { createAsyncThunk, createSlice } from '@reduxjs/toolkit'
import { api } from '../api.js'
import { isExpired, logout, withdraw } from './authSlice.js'

// 같은 브라우저를 여러 계정이 써도 섞이지 않도록 사용자별로 저장
const saveKey = (userId) => `wizard-escape-game:${userId}`
const storage = {
  get: (u) => { try { return localStorage.getItem(saveKey(u)) } catch { return null } },
  set: (u, id) => { try { localStorage.setItem(saveKey(u), id) } catch { /* 저장 불가 환경 */ } },
  clear: (u) => { try { localStorage.removeItem(saveKey(u)) } catch { /* 저장 불가 환경 */ } },
}

export const startGame = createAsyncThunk('game/start', async (_, { getState }) => {
  const userId = getState().auth.user.id
  const game = await api.createGame()
  storage.set(userId, game.id)
  return game
})

export const resumeGame = createAsyncThunk('game/resume', async (_, { getState }) => {
  const userId = getState().auth.user.id
  const id = storage.get(userId)
  if (!id) return null
  try {
    return await api.getGame(id)
  } catch (e) {
    if (e.code === '404') storage.clear(userId)
    throw e
  }
})

export const leaveGame = createAsyncThunk('game/leave', (_, { getState }) => {
  storage.clear(getState().auth.user.id)
})

export const refreshGame = createAsyncThunk('game/refresh', (_, { getState }) =>
  api.getGame(getState().game.data.id))

export const inspectObject = createAsyncThunk('game/inspect', (key, { getState }) =>
  api.inspect(getState().game.data.id, key))

export const submitAnswer = createAsyncThunk('game/answer', ({ key, answer }, { getState }) =>
  api.answer(getState().game.data.id, key, answer))

export const askHint = createAsyncThunk('game/chat', (message, { getState }) =>
  api.chat(getState().game.data.id, message))

const initialState = { data: null, selected: null, notice: '', error: '', asking: false }

const slice = createSlice({
  name: 'game',
  initialState,
  reducers: {
    tick(state) {
      const g = state.data
      if (g?.status === 'playing' && g.remaining_seconds > 0) g.remaining_seconds -= 1
    },
    closeModal(state) {
      state.selected = null
      state.notice = ''
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(leaveGame.fulfilled, () => initialState)
      .addCase(logout.fulfilled, () => initialState)
      .addCase(withdraw.fulfilled, () => initialState)
      .addCase(startGame.fulfilled, (_, { payload }) => ({ ...initialState, data: payload }))
      .addCase(resumeGame.fulfilled, (state, { payload }) => { state.data = payload })
      .addCase(refreshGame.fulfilled, (state, { payload }) => { state.data = payload })
      .addCase(inspectObject.fulfilled, (state, { payload }) => {
        state.selected = payload
        state.notice = ''
      })
      .addCase(submitAnswer.fulfilled, (state, { payload }) => {
        state.data = payload.state
        state.notice = payload.message
      })
      .addCase(askHint.pending, (state) => { state.asking = true })
      .addCase(askHint.fulfilled, (state, { payload }) => {
        state.asking = false
        state.data.chat.push({ question: payload.question, reply: payload.reply })
        state.data.hints_left = payload.hints_left
      })
      .addCase(askHint.rejected, (state) => { state.asking = false })
      .addMatcher((a) => a.type.startsWith('game/') && a.type.endsWith('/pending'),
        (state) => { state.error = '' })
      .addMatcher((a) => a.type.startsWith('game/') && a.type.endsWith('/rejected'),
        (state, { error }) => { state.error = error.message })
      .addMatcher(isExpired, () => initialState)
  },
})

export const { tick, closeModal } = slice.actions
export default slice.reducer
