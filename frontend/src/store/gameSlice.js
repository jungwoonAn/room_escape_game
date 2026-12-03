import { createAsyncThunk, createSlice } from '@reduxjs/toolkit'
import { api } from '../api.js'

const SAVE_KEY = 'wizard-escape-game'
const storage = {
  get: () => { try { return localStorage.getItem(SAVE_KEY) } catch { return null } },
  set: (id) => { try { localStorage.setItem(SAVE_KEY, id) } catch { /* 저장 불가 환경 */ } },
  clear: () => { try { localStorage.removeItem(SAVE_KEY) } catch { /* 저장 불가 환경 */ } },
}

export const startGame = createAsyncThunk('game/start', async (nickname) => {
  const game = await api.createGame(nickname)
  storage.set(game.id)
  return game
})

export const resumeGame = createAsyncThunk('game/resume', async () => {
  const id = storage.get()
  if (!id) return null
  try {
    return await api.getGame(id)
  } catch (e) {
    if (e.status === 404) storage.clear()
    throw e
  }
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
    leaveGame() {
      storage.clear()
      return initialState
    },
  },
  extraReducers: (builder) => {
    builder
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
  },
})

export const { tick, closeModal, leaveGame } = slice.actions
export default slice.reducer
