async function request(path, body) {
  const res = await fetch(`/api${path}`, body && {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const message = typeof data.detail === 'string' ? data.detail : '요청에 실패했습니다.'
    throw Object.assign(new Error(message), { status: res.status })
  }
  return data
}

export const api = {
  createGame: (nickname) => request('/games', { nickname }),
  getGame: (id) => request(`/games/${id}`),
  inspect: (id, key) => request(`/games/${id}/inspect`, { object_key: key }),
  answer: (id, key, answer) => request(`/games/${id}/puzzles/${key}/answer`, { answer }),
  chat: (id, message) => request(`/games/${id}/chat`, { message }),
  rankings: () => request('/rankings'),
}
