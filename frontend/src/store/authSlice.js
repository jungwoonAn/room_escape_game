import { createAsyncThunk, createSlice } from '@reduxjs/toolkit'
import { api, tokenStore } from '../api.js'

const signIn = async (call) => {
  const { access_token, user } = await call
  tokenStore.set(access_token)
  return user
}

export const login = createAsyncThunk('auth/login', (form) => signIn(api.login(form)))
export const register = createAsyncThunk('auth/register', (form) => signIn(api.register(form)))

export const loadUser = createAsyncThunk('auth/load', async () =>
  (tokenStore.get() ? api.me() : null))

export const logout = createAsyncThunk('auth/logout', async () => {
  try {
    await api.logout()
  } catch (e) {
    if (e.code !== '401') throw e // 서버에서 폐기하지 못했으면 로그인 상태를 유지
  }
  tokenStore.clear()
})

export const withdraw = createAsyncThunk('auth/withdraw', async (password) => {
  await api.withdraw(password)
  tokenStore.clear()
})

// 어느 요청이든 401이면 로그인이 풀린 것
export const isExpired = (action) => action.type.endsWith('/rejected') && action.error?.code === '401'

const slice = createSlice({
  name: 'auth',
  initialState: { user: null, ready: false, error: '' },
  reducers: {
    clearError(state) { state.error = '' },
  },
  extraReducers: (builder) => {
    const signedIn = (state, { payload }) => {
      state.user = payload
      state.ready = true
    }
    const signedOut = (state) => { state.user = null }
    builder
      .addCase(login.fulfilled, signedIn)
      .addCase(register.fulfilled, signedIn)
      .addCase(loadUser.fulfilled, signedIn)
      .addCase(loadUser.rejected, (state) => { state.ready = true })
      .addCase(logout.fulfilled, signedOut)
      .addCase(withdraw.fulfilled, signedOut)
      .addMatcher((a) => a.type.startsWith('auth/') && a.type.endsWith('/pending'),
        (state) => { state.error = '' })
      .addMatcher((a) => a.type.startsWith('auth/') && a.type.endsWith('/rejected'),
        (state, { error }) => { state.error = error.message })
      .addMatcher(isExpired, (state, { error }) => {
        tokenStore.clear()
        state.user = null
        state.error = error.message
      })
  },
})

export const { clearError } = slice.actions
export default slice.reducer
