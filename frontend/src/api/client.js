/**
 * 通用 HTTP 请求封装（严格对齐 API_SPEC.md）
 * - 自动携带 Authorization: Bearer <token>
 * - 统一解析 { code, data, message } 响应结构
 * - 收到 401 自动清理登录态并跳转至 /login
 */

const TOKEN_KEY = 'taskflow_token'
const API_BASE = import.meta.env.VITE_API_BASE_URL || ''

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token) {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token)
  }
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
}

export class ApiError extends Error {
  constructor(message, { status = 0, code = 0, endpoint = '' } = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.endpoint = endpoint
  }
}

/**
 * 发起 API 请求并返回解包后的 data
 * @param {string} path 例如 '/api/items'
 * @param {{ method?: string, body?: object, params?: Record<string, any>, auth?: boolean }} options
 */
export async function request(path, options = {}) {
  const { method = 'GET', body, params, auth = true } = options

  let url = `${API_BASE}${path}`
  if (params) {
    const searchParams = new URLSearchParams()
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        searchParams.set(key, String(value))
      }
    })
    const query = searchParams.toString()
    if (query) url += `?${query}`
  }

  const headers = {
    Accept: 'application/json',
  }

  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
  }

  if (auth) {
    const token = getToken()
    if (token) {
      headers.Authorization = `Bearer ${token}`
    }
  }

  let response
  try {
    response = await fetch(url, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new ApiError('无法连接到后端服务，请确认 FastAPI 已在 8000 端口启动', {
      status: 0,
      endpoint: `${method} ${path}`,
    })
  }

  let payload = null
  const contentType = response.headers.get('content-type') || ''
  if (contentType.includes('application/json')) {
    try {
      payload = await response.json()
    } catch {
      payload = null
    }
  }

  const isBusinessError =
    payload && typeof payload.code === 'number' && (payload.code < 200 || payload.code >= 300)

  if (!response.ok || isBusinessError) {
    const status = response.status
    const code = payload?.code || status
    // 兼容统一格式 message / msg，以及 FastAPI 默认异常 detail 字段
    const message =
      payload?.message ||
      payload?.msg ||
      (typeof payload?.detail === 'string' ? payload.detail : null) ||
      `请求失败 (${status})`

    if (status === 401 && auth) {
      clearToken()
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }

    throw new ApiError(message, {
      status,
      code,
      endpoint: `${method} ${path}`,
    })
  }

  // 解包统一响应结构 { code, data, message }
  if (payload && Object.prototype.hasOwnProperty.call(payload, 'data')) {
    return payload.data
  }
  return payload
}

/**
 * 探测后端 /api/health 是否已启动
 */
export async function checkHealth() {
  return request('/api/health', { method: 'GET', auth: false })
}
