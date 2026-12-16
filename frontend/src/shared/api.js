const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')
const TOKEN_KEY = 'jasno_access_token'

export function saveAccessToken(token) { localStorage.setItem(TOKEN_KEY, token) }
export function getAccessToken() { return localStorage.getItem(TOKEN_KEY) }
export function clearAccessToken() { localStorage.removeItem(TOKEN_KEY) }

export async function apiRequest(path, options = {}) {
  const headers = new Headers(options.headers || {})
  if (options.body && !headers.has('Content-Type')) headers.set('Content-Type', 'application/json')
  const token = getAccessToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)

  let response
  try {
    response = await fetch(`${API_URL}${path}`, { ...options, headers })
  } catch {
    throw new Error('Не удалось связаться с сервером. Проверьте подключение и попробуйте ещё раз.')
  }

  if (response.status === 204) return null
  const payload = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = payload?.detail
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg).join(' ')
      : typeof detail === 'string' ? detail : 'Не удалось выполнить запрос. Попробуйте ещё раз.'
    if (response.status === 401) clearAccessToken()
    throw new Error(message)
  }
  return payload
}

export const api = {
  register: (data) => apiRequest('/auth/register', { method: 'POST', body: JSON.stringify(data) }),
  login: (data) => apiRequest('/auth/login', { method: 'POST', body: JSON.stringify(data) }),
  googleLogin: (credential) => apiRequest('/auth/google', { method: 'POST', body: JSON.stringify({ credential }) }),
  logout: () => apiRequest('/auth/logout', { method: 'POST' }),
  profile: () => apiRequest('/users/me'),
  updateProfile: (data) => apiRequest('/users/me', { method: 'PATCH', body: JSON.stringify(data) }),
  courses: () => apiRequest('/courses?offset=0&limit=100'),
  course: (courseId) => apiRequest(`/courses/${courseId}`),
  myCourses: () => apiRequest('/courses/me'),
  enrollInCourse: (courseId) => apiRequest(`/courses/${courseId}/enroll`, { method: 'POST' }),
  lessons: () => apiRequest('/lessons?offset=0&limit=100'),
  lesson: (lessonId) => apiRequest(`/lessons/${lessonId}`),
  lessonProgressById: (lessonId) => apiRequest(`/lessons/${lessonId}/progress`),
  lessonProgress: () => apiRequest('/lessons/progress/me?offset=0&limit=100'),
  lessonTasks: (lessonId) => apiRequest(`/lessons/${lessonId}/tasks?offset=0&limit=100`),
  taskAttempts: (taskId) => apiRequest(`/tasks/${taskId}/attempts/me?offset=0&limit=100`),
  submitTask: (taskId, userAnswer) => apiRequest(`/tasks/${taskId}/attempts`, {
    method: 'POST', body: JSON.stringify({ user_answer: userAnswer }),
  }),
  words: () => apiRequest('/words/me?offset=0&limit=100'),
  wordCatalog: () => apiRequest('/words?offset=0&limit=100'),
  lessonWords: (lessonId) => apiRequest(`/lessons/${lessonId}/words?offset=0&limit=100`),
  saveWord: (wordId) => apiRequest(`/words/${wordId}/save`, { method: 'POST' }),
  removeWord: (wordId) => apiRequest(`/words/${wordId}/save`, { method: 'DELETE' }),
  answerWord: (wordId, isCorrect) => apiRequest(`/words/${wordId}/answer`, {
    method: 'POST', body: JSON.stringify({ is_correct: isCorrect }),
  }),
  startLesson: (lessonId) => apiRequest(`/lessons/${lessonId}/progress/start`, { method: 'POST' }),
}
