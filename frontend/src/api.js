const TOKEN_KEY = 'wizard-escape-token'

export const tokenStore = {
  get: () => { try { return localStorage.getItem(TOKEN_KEY) } catch { return null } },
  set: (token) => { try { localStorage.setItem(TOKEN_KEY, token) } catch { /* 저장 불가 환경 */ } },
  clear: () => { try { localStorage.removeItem(TOKEN_KEY) } catch { /* 저장 불가 환경 */ } },
}

async function request(path, { method, body } = {}) {
  const token = tokenStore.get()
  const res = await fetch(`/api${path}`, {
    method: method ?? (body ? 'POST' : 'GET'),
    headers: {
      ...(body && { 'Content-Type': 'application/json' }),
      ...(token && { Authorization: `Bearer ${token}` }),
    },
    body: body && JSON.stringify(body),
  })
  if (res.status === 204) return null
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    // 422는 detail이 배열
    const detail = Array.isArray(data.detail) ? data.detail[0]?.msg?.replace('Value error, ', '') : data.detail
    // createAsyncThunk는 name, message, code만 보존
    throw Object.assign(new Error(detail || '요청에 실패했습니다.'), { code: String(res.status) })
  }
  return data
}

export const api = {
  register: (form) => request('/auth/register', { body: form }),
  login: ({ username, password }) => request('/auth/login', { body: { username, password } }),
  logout: () => request('/auth/logout', { method: 'POST' }),
  me: () => request('/users/me'),
  withdraw: (password) => request('/users/me', { method: 'DELETE', body: { password } }),
  createGame: () => request('/games', { body: {} }),
  getGame: (id) => request(`/games/${id}`),
  inspect: (id, key) => request(`/games/${id}/inspect`, { body: { object_key: key } }),
  answer: (id, key, answer) => request(`/games/${id}/puzzles/${key}/answer`, { body: { answer } }),
  chat: (id, message) => request(`/games/${id}/chat`, { body: { message } }),
  rankings: () => request('/rankings'),
}
